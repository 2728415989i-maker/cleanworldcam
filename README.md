# cleanworldcam

看世界，但只看干净的。

一个零依赖的 Python 小工具，收集官方公开摄像头：美国国家公园、南极科考站，还有 NASA 国际空间站直播。没有私人摄像头，没有定位，不用账号不用 key。

## 为什么做这个

有些摄像头聚合项目会收录别人没设密码的私人摄像头，那不是主人愿意公开的。这个项目只收官方机构明确给公众看的：

- 美国国家公园管理局（NPS）：黄石 9 个（猛犸温泉、沃什伯恩山、北/西/东入口等），空气资源处 10 个（大峡谷、优胜美地、大提顿、布莱斯、阿卡迪亚、约书亚树、雷尼尔山、奥林匹克、红杉国王峡谷、谢南多厄）
- NOAA 南极阿蒙森-斯科特站 1 个（卫星中继，间歇可用）
- NASA 国际空间站直播 2 条（太空看地球高清版、含舱内画面版）

每个图片地址都验证过能返回 JPEG。USGS 火山摄像头对诚实 User-Agent 返回 403，就直接排除了，不绕过。

## 用法

Python 3 标准库，零依赖。

```bash
python3 cleanworldcam.py list              # 列出全部
python3 cleanworldcam.py search 黄石        # 按关键词搜（中文标题可搜）
python3 cleanworldcam.py search 太空
python3 cleanworldcam.py random            # 随机一个
python3 cleanworldcam.py look yellowstone-mammoth   # 下载当前快照到 ~/worldcam-clean/
python3 cleanworldcam.py look iss-earth-hd          # 返回空间站直播链接
python3 cleanworldcam.py sources           # 来源说明和排除清单
```

输出是 JSON，方便 AI agent 调用。也可以当 Muse / AI agent 的技能用，见 `SKILL.md`。

## 说明

- 快照不是视频，刷新间隔约 1–15 分钟。夜里、云雪会让画面黑或白，看图里的时间戳。
- 空间站 90 分钟绕地球一圈，飞到夜面画面变黑是正常的，等几分钟。
- 全球范围的公开摄像头可以看 Windy 官方 API（免费 key）。

## 许可

MIT。摄像头画面版权归各自机构（NPS、NOAA、NASA 均为美国政府机构，画面一般为公有领域）。
