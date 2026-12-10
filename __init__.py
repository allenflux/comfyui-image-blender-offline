import torch

from ._offline_memory import check_allocation
from .blend_modes.index import blend_functions
from .blend_modes_enum import BlendModes


def _blend_workspace(base_image, blend_image, mode):
    # Allow for promoted intermediates and overlap inside nested torch.where
    # and gamut conversion. Normal returns one of the inputs.
    if mode is BlendModes.MIX_NORMAL:
        return 0
    elements = base_image.numel()
    element_size = max(4, base_image.element_size(), blend_image.element_size())
    workspace = 12 * elements * element_size
    if mode is BlendModes.LIGHTEN_FLAT_LIGHT:
        # Boolean indexing can materialize a worst-case int64 coordinate list
        # with one coordinate per dimension for every selected RGB element.
        workspace += 2 * base_image.ndim * elements * 8
    if mode.value.startswith(("hsl:", "hsi:", "hsv:", "hsy:")):
        # Channel min/max and saturation retain index tensors alongside planes.
        workspace += 4 * (elements // 3) * 8
    return workspace


class ImageBlender:
    def __init__(self):
        self.blend_functions = blend_functions

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "base_image": ("IMAGE",),
                "blend_image": ("IMAGE",),
                "strength": ("FLOAT", {
                    "default": 1,
                    "min": 0.0,
                    "max": 1.0,
                    "step": 0.01
                }),
                "blend_mode": (
                    [mode.value for mode in BlendModes],
                    {"default": BlendModes.MIX_NORMAL.value}
                ),
            },
            "optional": {
                "mask": ("MASK",),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "blend"
    CATEGORY = "ImageBlender"

    def blend(self, base_image: torch.Tensor, blend_image: torch.Tensor, strength: float, blend_mode: str, mask: torch.Tensor = None) -> tuple:
        assert base_image.shape == blend_image.shape, "Base and blend images must have the same shape"
        assert base_image.shape[-1] == 3, "Input images must have 3 channels (RGB)"

        mode = BlendModes(blend_mode)
        check_allocation(_blend_workspace(base_image, blend_image, mode), base_image.device,
                         "Image Blender blend mode workspace")
        blend_function = self.blend_functions.get(mode, lambda x, y: x)
        result = blend_function(base_image, blend_image)

        if mask is not None:
            # Ensure mask has the same number of channels as the images
            if mask.dim() == 3:
                mask = mask.unsqueeze(-1).expand(-1, -1, -1, base_image.shape[-1])

            if mask.size() != base_image.size():
                print(f"WARN: Mask size {mask.size()} is different from image size {base_image.size()}, mask is ignored")
            else:
                # Two weighted images, the inverse mask and the sum overlap.
                element_size = max(base_image.element_size(), result.element_size(), mask.element_size())
                check_allocation(4 * result.numel() * element_size, result.device,
                                 "Image Blender mask composition")
                result = result * mask + base_image * (1 - mask)

        # Apply opacity
        element_size = max(4, base_image.element_size(), result.element_size())
        check_allocation(3 * result.numel() * element_size, result.device,
                         "Image Blender opacity and output")
        result = result * strength + base_image * (1 - strength)
        # Normalize the result
        result = torch.clamp(result, 0, 1)
        return (result,)

NODE_CLASS_MAPPINGS = {
    "ImageBlender": ImageBlender
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ImageBlender": "ImageBlender"
}
