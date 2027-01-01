---
name: cleanworldcam
description: Look at curated official public webcams (US national parks, South Pole, NASA ISS live stream) with verified snapshot images. No private cameras, no location, no account or key. Use when the user wants to see a national park, the South Pole, or Earth from the space station.
---

# cleanworldcam

零依赖 Python 工具，只收官方公开摄像头。入口 `cleanworldcam.py`，输出 JSON。

```bash
python3 cleanworldcam.py list
python3 cleanworldcam.py search <关键词>     # 中文标题可搜，如 黄石、太空
python3 cleanworldcam.py random
python3 cleanworldcam.py look <id>           # 快照存到 ~/worldcam-clean/<id>.jpg；直播类返回链接
python3 cleanworldcam.py sources
```

规则：

- 只用清单里的官方摄像头，不要添加私人或未设密码的摄像头，不要定位，不要伪装 User-Agent 绕过访问控制。
- 快照刷新约 1–15 分钟，报“当前画面”前先看图内时间戳；夜里画面黑是正常的。
- 空间站直播飞到地球夜面会变黑，等几分钟再看。
