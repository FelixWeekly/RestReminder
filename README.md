<h1>
  <picture>
    <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="docs/readme/cover-night-small.png">
    <source media="(max-width: 640px)" srcset="docs/readme/cover-day-small.png">
    <source media="(prefers-color-scheme: dark)" srcset="docs/readme/cover-night.png">
    <img src="docs/readme/cover-day.png" width="100%" alt="Rest Reminder · Windows 休息提醒器。每二十分钟，抬头看看远处。">
  </picture>
</h1>

**[↓ 下载 Windows 版 · v2.0.0](https://github.com/FelixWeekly/RestReminder/releases/download/v2.0.0/RestReminder.exe)**　 ·　[版本说明](https://github.com/FelixWeekly/RestReminder/releases/tag/v2.0.0)　 ·　[SHA-256 校验](https://github.com/FelixWeekly/RestReminder/releases/download/v2.0.0/SHA256SUMS.txt)

Rest Reminder 在 Windows 桌面上提醒你抬头望远，也帮你记着起身走动的时间。下载后，把 `RestReminder.exe` 放进可写入的文件夹，双击打开，点 **启动提醒**。程序可离线运行，已自带 Python 环境。

## 两小时里，怎么休息？

封面上的表盘走完一圈是两小时。按默认设置，每走一大格，就到了一个休息的节点。

| 到了这一刻 | 给自己一点时间 |
| :--- | :--- |
| **20 分钟** | 屏幕角落出现小提醒。把视线移向远处，20 秒后提醒自行收起，也可以点「知道了」。 |
| **2 小时** | 居中的休息窗开始 60 秒倒计时。起身走走，等它结束，或点「跳过」开始下一轮。两种提醒同时到期时，优先进入这次长休息。 |

想先看看弹窗，点 **立即测试**。预览期间，正式提醒照常计时。想调整节奏，先停止提醒，改好两次提醒的间隔和休息时长，再重新启动；大提醒的间隔应长于小提醒。

## Jot，旁注

> *jot something down*，随手记下几笔。

打开 **悬浮窗**，那枚蜂黄色、右上角折起的书签就是 Jot。闲着时它会眨眼，犯困时会打哈欠。把它拖到屏幕另一边，它会随手势轻轻倾斜，放下时再朝你笑一下。

**单击 Jot** 可以展开两组提醒的剩余时间和副时钟。副时钟支持正计时，也可以从 5、15、25 分钟开始倒数。点「收起」或按 `Esc`，就又是一枚小书签。

**右键 Jot 或详情窗** 可以直接关闭悬浮窗。主窗口最小化时，提醒和副时钟继续运行；关闭主窗口则退出程序。

## 设置和源码

<details>
<summary><strong>升级时，怎样保留我的设置？</strong></summary>

提醒间隔、休息时长、悬浮窗的位置和置顶偏好保存在程序旁的 `config.json`。退出旧版，把新 EXE 放回原来的文件夹，下次打开就会沿用这些设置。

</details>

<details>
<summary><strong>从源码运行计时核心</strong></summary>

仓库中的核心与 Windows 成品共用同一套提醒调度、副时钟和配置读写逻辑。安装 Python 3.10 或更高版本，在仓库目录运行下面的命令，即可在终端启动提醒。核心只依赖 Python 标准库，按 `Ctrl+C` 退出。

```powershell
python rest_reminder.py
```

要验证大小提醒同时到期、长休息后重置，以及副时钟暂停与恢复等行为，可运行核心测试。

```powershell
python -m unittest discover -s tests -p test_core.py -v
```

[查看计时核心](reminder_core.py) · [阅读测试](tests/test_core.py)

</details>

<details>
<summary><strong>开发中 · Windows 桌面和任务栏图标分开加载</strong></summary>

在不同的显示缩放比例下，桌面快捷方式和任务栏可能需要相同尺寸的图标。[图标模块](windows_icons.py) 会生成两套图标。打包时将 `app.ico` 嵌入 EXE，保留桌面图标的细节。程序运行时从 `taskbar.ico` 加载简化图案，按显示缩放比例选择尺寸。

上方的 v2.0.0 下载尚未包含这项改动。[图标测试](tests/test_windows_icons.py) 使用纯色图像，无需 Jot 原画。安装 Pillow 后可运行全部图标测试。

```powershell
python -m unittest discover -s tests -p test_windows_icons.py -v
```

</details>

---

核心源代码采用 **GNU GPL v3.0 only**。分发受该许可证约束的修改版时，应按条款向接收者提供相应源码。[完整许可证](LICENSE)

**Jot（旁注）** 的角色形象、表情、动画美术和应用图标由作者保留权利，仅授权随官方 Rest Reminder 成品使用。单独提取、再分发或用于其他作品，请先取得作者授权。
