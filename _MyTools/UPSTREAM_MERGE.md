# RGB MoCap 上游合并说明

本地扩展基于 `5580ab3`（2026-12-10，Keep ranged motion corrections local to their contact boundaries）。之前的基线依次是 `90f5a4f`（2026-12-05）、`7ddc407`（2026-12-03）、`1842809`（2026-11-29）和 `174fe46`。`export/` 保存 Biped 手腕和手指校准、BVH 转 Max 的 Python 实现及 MAXScript。`correction/` 保存 AutoGenerate 使用的根位移平滑。`tests/` 保存导出回归测试。

上游在 `174fe46` 把 PEAR 实时跟踪整体迁到 [RGB MoCap Live](https://github.com/toyxyz/rgbmocap_live)。本地跟随该决定：`mocap/pear/`、PEAR 模型行、`pear_ui`/`pear_runtime` 与 `tools/setup_pear.py` 不再存在，遗留安装由 `mocap/legacy_pear_removal.py` 清理；相机对齐 overlay 现在只供 MAMMA gravity 使用。

## 本轮合并（`90f5a4f`..`5580ab3`）

上游为 Stay in Place 与 Hand Floor Guard 增加帧范围：两条选项轨迹 `stay_in_place`、
`hand_floor_guard` 保存在接触修订的 `options` 下，`mocap/option_tracks.py` 是唯一列表
（轨迹键、`--track` 名、行标签、启用条件与提示），时间轴在 Body 之上新增 **Options**
组，**Reset Locks** 与不带 `--track` 的 `contacts reset` 只重置接触时长，CLI 增加
`contacts set PROJECT RANGES.json --track stay-in-place|hand-floor-guard`。帧范围外的
修正保持局部（切边、0.2 s 边缘缓动、Stay in Place 只统计区间内的漂移边）。另在 Windows
Git 发行版加入无控制台的 `RGBMoCap.exe`（`installer/Launcher.cs`、`tools/build_launcher.py`、
`assets/rgbmocap.ico`，安装时由 `tools/git_managed_install.py` 构建，失败只提示并回退
`RGBMoCap.cmd`），并在 Blender 下载返回 403 时由 `tools/support_components.py` 给出手动
放包的恢复指引；`docs/VALIDATION.md` 记录了两条帧范围的测量结果。合并时的处理：

| 位置 | 合并方式 |
| --- | --- |
| `mocap/correction.py` | 唯一代码冲突：采用上游 `options_config(options,body_ranges)`。本地 `smooth_root_xz` 仍只作关键字参数，`_MyTools.correction.root_smoothing` 的调用与 `body.ground` 之后的水平平滑不变。 |
| `docs/USER_GUIDE.md` | Body Contact options 冲突采用上游措辞（Hand Floor Guard 的 Options 行、切边建议与 0.2 s 边缘缓动）；本地 `.max`、Biped 与 `_MyTools` 导出说明全部保留。 |
| `mocap/footlock_editor.py`、`timeline_editor.py`、`foot_contacts.py`、`stay_in_place.py`、`body_contacts.py`、`flow_correction.py`、`gui.py`、`cli_arguments.py`、`cli_tools.py`、`workspace_ui.py`、`worker.py` | 上游本轮未与本地改动重叠，自动合并；`option_tracks.py` 进入修正代码标识。本地的 `save_max`/`object_fbx` 阶段、Biped 导出与 `.max` 发布校验保持不变。 |
| `.gitignore` | 采用上游新增的 `!/tests/test_launcher_build.py`，本地导出忽略规则不变。 |
| 发布路径 | 本地 `tools/build_release.py` 的 PyInstaller 发行扫描 `mocap`、`_MyTools`、`assets` 等目录，不包含 `installer/`；`Launcher.cs` 只服务 Git 发行版的 `install.cmd`。 |
| `SOURCE_MANIFEST.json` | 合并提交后按 `git ls-tree` 重新生成，补上 `assets/rgbmocap.ico`、`installer/Launcher.cs`、`tools/build_launcher.py`、`tests/test_launcher_build.py` 与 `mocap/option_tracks.py`。 |

遇到冲突时，先采用上游的任务调度、相机选项和导出发布逻辑，再接回表中选项和调用。检查桌面菜单、worker 路由、安装包文件和自动化兼容入口。

## 上一次合并（`7ddc407`..`90f5a4f`）

上游为 Body Contact 增加可选的 Hand Floor Guard 与 Knee Pin（保持接触优先级），
为 GEM-X 增加可选的躯干时间平滑（GUI、默认值、CLI 与文档，并在重新修正时保留
平滑选择与 root travel），为时间轴增加 **Apply Contact to Entire Track** /
**Clear Entire Track** 动作和实验性 Stay in Place，并为 VMD 导出增加实验性 PMX
足 IK（`mocap/retarget/vmd_foot_ik.py`，保持足 IK 活动并为 Center/Center2 选择
兼容动作）。合并时的处理：

| 位置 | 合并方式 |
| --- | --- |
| `mocap/correction.py` | 采用上游的 `automatic_plan`、`frozen` 分段、`stay_plan`/`automatic_ranges`、`BodyContacts` 的 `options_config` 与 `finish` 的 `hand_points`。本地 `smooth_root_xz` 保留为仅关键字参数，在 `body.ground` 之后平滑水平偏移。 |
| `mocap/correction_settings.py` | 保留上游 `hand_floor_guard`、`knee_pin`、`stay_in_place` 字段；`smooth_root_xz` 仍只在显式 `True` 时写入。 |
| `mocap/worker.py` | ExMR 的 `prepare` 在修正选项里同时写入上游新字段与 `RGB_MOCAP_SMOOTH_ROOT_XZ` 触发的 `smooth_root_xz`。 |
| `docs/USER_GUIDE.md` | 三处冲突采用上游措辞（Body Contact options、时间轴右键动作、Stay in Place）；本地 `.max`、Biped 与 `_MyTools` 导出说明全部保留。 |
| 其余新增文件 | `mocap/gemx_options.py`、`mocap/gemx_smoothing.py`、`mocap/stay_in_place.py`、`mocap/retarget/vmd_foot_ik.py` 及其测试直接采用上游。 |
| `SOURCE_MANIFEST.json` | 合并提交后按 `git ls-tree` 重新生成，`tools/check_source.py` 通过。 |

遇到冲突时，先采用上游的任务调度、相机选项和导出发布逻辑，再接回表中选项和调用。检查桌面菜单、worker 路由、安装包文件和自动化兼容入口。

## 再上一次合并（`1842809`..`7ddc407`）

上游新增实验性物体跟踪（SAM 3.1 人物锚定的物体轨迹、可选 `Setup_MoSE3.cmd` 源码、
`object_worker_boot.py`、物体 FBX 导出），只作用于预览端的视频隐私控制（像素化
与隐藏视频），最近项目菜单及其在处理中的安全重开，时间轴 `[`/`]` 修剪快捷键，
视频帧时序与 Original FPS（含视频流结尾和 GEM-X trim 夹取），以及 SAM 3.1
显存削减和排除点击。合并时的处理：

| 位置 | 合并方式 |
| --- | --- |
| `mocap/gui.py` | 只出现一处冲突：派生文件保存阶段同时保留本地 `save_max` 与上游新增的 `object_fbx`，其余采用上游。 |
| `docs/USER_GUIDE.md` | 冲突处采用上游措辞：`people_ui.py` 现在把侧栏页签标为 **Track**/**Stream**，故写入 **Track** 标签页。本地 `.max`、Biped 与 `_MyTools` 导出说明全部保留。 |
| `mocap/export_copy.py`、`mocap/worker.py`、`mocap/worker_progress.py`、`mocap/workflow_jobs.py`、`mocap/source_export_dialog.py`、`_MyTools/` | 上游本轮未触碰这些文件，自动合并；`.max` 格式、`save_max` 阶段、`smooth_root_xz` 与 Biped 校准保持不变。 |
| `SOURCE_MANIFEST.json` | 按 `git ls-tree` 的跟踪文件重新生成，补上此前遗漏的 `mocap/first_person/`、`mocap/body_contacts.py`、`docs/samples/` 与本轮新增模块和测试；`tools/check_source.py` 通过。 |

遇到冲突时，先采用上游的任务调度、相机选项和导出发布逻辑，再接回表中选项和调用。检查桌面菜单、worker 路由、安装包文件和自动化兼容入口。

## 更早的合并（`174fe46`..`1842809`）

上游新增 Body Contact、手动相机调整、ViDiHand2 第一人称、PromptHMR FastCam/GeoCalib、Unreal 烘焙等，并重写了 BVH 导出的参考几何与自动地面逻辑。合并时的处理：

| 位置 | 合并方式 |
| --- | --- |
| `mocap/export_copy.py` | 采用上游骨架：读取 `{kind}_mixamo.json` 与资产 `fbx_rest` 得到鞋底间隙、`{kind}_correction.json` 得到自动地面，按 source/metadata/asset/receipt 的校验戳发布，并拒绝第一人称导出。在此之上接回本地 `max_scene`：`.max` 目标、`save_max` 阶段和 `_MyTools.export.max_export` 转换。 |
| `mocap/correction.py`、`mocap/correction_settings.py` | 保留上游 `body`（Body Contact 支撑）参数与 `body_contact` 选项。本地 `smooth_root_xz` 继续是仅关键字参数，在 `body.ground` 之后只平滑水平偏移，不改变膝、胫或臀部的支撑高度。 |
| `mocap/worker.py` | ExMR 的 `prepare` 在修正选项里同时写入 `body_contact` 与 `RGB_MOCAP_SMOOTH_ROOT_XZ` 触发的 `smooth_root_xz`。 |
| `tests/test_cli_workflows.py` | 上游的地面导出测试构造扁平 52 骨层级；Biped 导出按名称校验手部链，故该测试改用完整 SMPL-H 层级和真实手部几何。 |
| `installer/source-resources.json` | 登记上游新增的 `docs/samples/prompthmr-fastcam.mp4`，`tools/check_source.py` 才能通过。 |
| `AGENTS.md`、`docs/AGENT_GUIDE.md`、`docs/USER_GUIDE.md` | 采用上游的安装路线、ViDiHand2 和 Body Contact 说明，保留本地 `.max` 导出、`_MyTools` 与 Windows Git/CMD 发行说明。 |

遇到冲突时，先采用上游的任务调度、相机选项和导出发布逻辑，再接回表中选项和调用。检查桌面菜单、worker 路由、安装包文件和自动化兼容入口。

## 原仓库修改点

| 文件 | 合并时保留的接入 |
| --- | --- |
| `mocap/biped_bvh.py` | 在 Character Studio 骨名与 ZXY 导出路径中调用手腕和手指校准。通用 BVH 继续走原路径。 |
| `mocap/source_export_dialog.py`、`mocap/gui.py`、`mocap/workflow_jobs.py` | SMPL 导出增加 `.max` 格式，保留 T-pose、移到原点、对称参考姿势、逐 take 导出和取消清理。 |
| `mocap/worker_progress.py`、`mocap/source_export_worker.py`、`mocap/export_copy.py` | `save_max` 复用 BVH worker，先生成 Biped BVH，再转换暂存文件。发布前检查源动作版本和场景位置，并保留原有覆盖策略。 |
| `mocap/worker.py`、`mocap/correction_settings.py`、`mocap/correction.py` | ExMR 的 `prepare` 在 `RGB_MOCAP_SMOOTH_ROOT_XZ=1` 时记录修正选项，接触求解前平滑水平骨盆补偿。普通修正默认关闭。 |
| `tools/bvh_to_max.py`、`pyproject.toml`、`tools/build_release.py` | 兼容 AutoGenerate 现有命令路径，发布包携带 `_MyTools` 和 MAXScript。 |
| `.gitignore`、`tools/check_source.py`、`SOURCE_MANIFEST.json`、`THIRD_PARTY_NOTICES.md`、`docs/USER_GUIDE.md` | 忽略本地导出，审查发布源文件，更新清单、授权和导出说明。`check_source.py` 在跳过 `runtime_camera_alignment` 的同时保留 `runtime_pear`，并把 `.max`/`.bip` 视为生成物。 |

## BVH 转 Max

从源码目录运行。默认输入为米制 Y-up 的 Humanoid52 BVH。对已校准的 FlowHMR 或 RGB MoCap Biped BVH 使用 `--profile biped`。需要本机已激活的 3ds Max。自定义安装位置可通过 `RGB_MOCAP_3DSMAX_BATCH` 指定。`--save-version 2024` 传给 MAXScript 的 `saveAsVersion:`，把场景另存为目标发布版本；省略时按本机版本保存，与目标版本相同时也走普通保存。

```powershell
.\runtime\python.exe -I -X utf8 -B tools\bvh_to_max.py input.bvh output.max
.\runtime\python.exe -X utf8 -B -m unittest discover -s _MyTools/tests
```

## 验证

```powershell
.\runtime\python.exe -X utf8 -B -m unittest discover -s _MyTools/tests
.\runtime\python.exe -X utf8 -B -c "from pathlib import Path; from mocap.runtime_registry import activate; activate(Path.cwd(), 'gui'); import unittest; unittest.main(module=None, argv=['unittest', 'discover', '-s', 'tests'])"
.\runtime\python.exe -X utf8 -B tools\check_source.py
.\runtime\python.exe -X utf8 -B tools\refresh_source_manifest.py 2026-12-10
```

`tools/refresh_source_manifest.py` 按 `git ls-tree` 的跟踪文件重算大小与 SHA-256（自身除外），合并后先提交代码再重新生成清单，避免把未提交的改动写入清单。

未安装 VGGT-Omega（`models/flowhmr/vggt_omega_1b_512.pt`）时，`tests/test_flow_intrinsics.py` 的相机选项测试会失败；这是模型环境缺失，不是合并回归。
