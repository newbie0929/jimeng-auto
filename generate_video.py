import base64
import os
import time
import urllib.request
from datetime import datetime

from volcengine.visual.VisualService import VisualService

ak = os.environ.get("VOLC_ACCESS_KEY_ID", "")
sk = os.environ.get("VOLC_ACCESS_KEY_SECRET", "")
prompt = os.environ.get("PROMPT", "让画面自然动起来，镜头轻微推进，光线流动")
req_key = os.environ.get("REQ_KEY", "jimeng_ti2v_v30_pro")
# 兼容旧工作流传入的标识：自动纠正为已开通的 Pro 版
if req_key in ("jimeng_i2v_first_v30", "i2v_recamera_v30_jimeng", "t2v_v30_jimeng"):
    req_key = "jimeng_ti2v_v30_pro"
seconds = int(os.environ.get("SECONDS", "5"))
image_file = os.environ.get("IMAGE_FILE", "")

if not ak or not sk:
    raise SystemExit("缺少 VOLC_ACCESS_KEY_ID 或 VOLC_ACCESS_KEY_SECRET 环境变量")

frames = 24 * seconds + 1
if frames not in (121, 241):
    raise SystemExit("秒数只支持 5 或 10")

# 选一张图片作为首帧
if not image_file:
    folder = "images"
    pngs = [f for f in os.listdir(folder) if f.lower().endswith((".png", ".jpg", ".jpeg"))] if os.path.isdir(folder) else []
    if not pngs:
        raise SystemExit("images/ 目录里没有可用图片，请先生成一张图片，或指定 IMAGE_FILE")
    image_file = os.path.join(folder, sorted(pngs)[-1])
if not os.path.isfile(image_file):
    raise SystemExit("找不到图片文件: " + image_file)

with open(image_file, "rb") as f:
    img_b64 = base64.b64encode(f.read()).decode("utf-8")
print("首帧图片: " + image_file)

service = VisualService()
service.set_ak(ak)
service.set_sk(sk)

form = {
    "req_key": req_key,
    "prompt": prompt,
    "binary_data_base64": [img_b64],
    "frames": frames,
}
print("提交图生视频任务, 接口标识=" + req_key + ", 时长=" + str(seconds) + "秒")
try:
    submit = service.cv_sync2async_submit_task(form)
except Exception as exc:
    msg = str(exc)
    if "50400" in msg or "Access Denied" in msg:
        raise SystemExit(
            "访问被拒绝(50400)：通常是视频服务未开通免费试用，或接口标识与开通的服务不匹配。"
            "可在 Actions 运行时更换 REQ_KEY 重试（如 jimeng_i2v_first_v30 / i2v_recamera_v30_jimeng）。\n原始错误: " + msg
        )
    raise

task_id = submit.get("data", {}).get("task_id")
if not task_id:
    raise SystemExit("提交任务未返回 task_id: " + str(submit))
print("任务已提交, task_id=" + task_id)

video_url = None
for i in range(180):
    result = service.cv_sync2async_get_result({"req_key": req_key, "task_id": task_id})
    data = result.get("data", {})
    status = data.get("status")
    if status == "done":
        video_url = data.get("video_url")
        b64s = data.get("binary_data_base64") or []
        if not video_url and not b64s:
            raise SystemExit("任务完成但未返回视频数据: " + str(data))
        break
    if status in ("failed", "error"):
        raise SystemExit("视频任务失败: " + str(data))
    if i % 6 == 0:
        print("生成中... (" + str(i + 1) + "/180)")
    time.sleep(5)
else:
    raise SystemExit("等待超时(15分钟)")

os.makedirs("videos", exist_ok=True)
name = datetime.now().strftime("%Y%m%d-%H%M%S") + ".mp4"
path = os.path.join("videos", name)
if video_url:
    print("下载视频中...")
    urllib.request.urlretrieve(video_url, path)
else:
    with open(path, "wb") as f:
        f.write(base64.b64decode(b64s[0]))
print("视频已保存: " + path)
