# 离线分发记录

- 上游包 `comfyui-image-blender@1.1.0`，作者 Trott Albert。保留原 MIT 许可证和版权声明、README 对 Krita 的来源说明。
- 构成运行时的 Python 源文件、README 和许可证与上游提交 [548cb7e5c6f6490a80baccaaf039c44ebc94a28c](https://github.com/vault-developer/comfyui-image-blender/commit/548cb7e5c6f6490a80baccaaf039c44ebc94a28c) 的文件摘要一致。发布版以官方 Registry ZIP 中的元数据为准。
- 官方 [Registry 条目](https://registry.comfy.org/nodes/comfyui-image-blender) 和 [发布 ZIP](https://cdn.comfy.org/vault-developer/comfyui-image-blender/1.1.0/node.zip)，输入 SHA-256 为 `33e11c9092ed4f01d3a96d953cb0960977779e9aee908c7861905eceba543871`。
- 发布为 `thirdparty/comfyui-image-blender-offline@1.1.0`。保留 `ImageBlender` 节点 ID、参数及各混合模式，显式声明包内 `blend_modes` Python 子包。移除发布 CI 和需要额外输入资源的开发示例。
- PyTorch 由 ComfyUI 镜像提供，混合实现通过相对导入从本包加载，无其他第三方依赖和安装钩子。
- 验收用例使用小尺寸红蓝 RGB 图，检查普通混合强度与可选遮罩。

## 上一版 1.1.0 的离线验收

- Platform: Linux x86_64 (Ubuntu 24.04), 3.12.3 (main, Nov 25 2026, 18:13:16) [GCC 13.3.0] 2.14.1+cpu glibc 2.39.
- Manager 4.6 and comfy-cli 1.29.0 rejected an incorrect ZIP digest and installed the validated artifact without pip, uv or node install hooks. The tool and application Python distributions were unchanged.
- ComfyUI registered the expected node IDs with external networking disabled.
- Representative workflow passed: RGB normal blend and zero-mask preservation.

## 1.1.1 内存检查

- 基线为私库不可变制品 `comfyui-image-blender-offline@1.1.0`，SHA-256 `43fc36feb5cbf73e0e5ba0a3be7e05ee335dab19164c5eb22c8fa8078eb9e6dc`。
- 分别在混合模式、遮罩合成和透明度输出计算前对对应设备做内存预算。计入 dtype 提升、同时驻留的整帧计算结果和高级布尔索引的坐标空间。节点保留原算法、颜色值和输出设备，超限由 ComfyUI 报告。

Maintenance repository: https://github.com/allenflux/comfyui-image-blender-offline
Upstream repository: https://github.com/vault-developer/comfyui-image-blender

## Memory acceptance

- Workflow checks ran without external network on Linux x86_64, Python 3.12 and PyTorch CPU.
- The real ComfyUI RAM guard accepted a request at its estimated budget and rejected a request one byte above the injected available RAM, before the guarded allocation. The next small workflow succeeded in the same service process.
- Probed guard: Image Blender opacity and output (9216 bytes).
- Observed service and container metrics: cgroup_limit=2621440000 bytes, cgroup_peak=526626816 bytes, VmHWM:	  558016 kB, oom_kill_delta=0.
- CUDA budget refusal and CUDA OOM recovery were tested by injection. Physical CUDA peak memory and model-dependent inference were outside this test.
- Representative workflow passed: RGB normal blend and zero-mask preservation.
- Representative workflow passed: RGB normal blend with guarded output.
