import base64
import os
import time
from datetime import datetime

from volcengine.visual.VisualService import VisualService

ak = os.environ.get("VOLC_ACCESS_KEY_ID", "")
sk = os.environ.get("VOLC_ACCESS_KEY_SECRET", "")
prompt = os.environ.get("PROMPT", "一只可爱的橘猫，高清")
req_key = os.environ.get("REQ_KEY", "jimeng_t2i_v40")

if not ak or not sk:
    raise SystemExit("缺少 VOLC_ACCESS_KEY_ID 或 VOLC_ACCESS_KEY_SECRET 环境变量")

service = VisualService()
service.set_ak(ak)
service.set_sk(sk)

form = {
    "req_key": req_key,
    "prompt": prompt,
    "force_single": True,
}

print("提交生图任务, 接口标识=" + req_key)
try:
    submit = service.cv_sync2async_submit_task(form)
except Exception as exc:
    msg = str(exc)
    if "50400" in msg or "Access Denied" in msg:
        raise SystemExit(
            "访问被拒绝(50400)：通常是接口标识与你开通的服务不匹配，"
            "或该服务未开通免费试用。请在 Actions 运行时更换 REQ_KEY 后重试。\n原始错误: " + msg
        )
    raise

task_id = submit["data"]["task_id"]
print("任务已提交, task_id=" + task_id)

for i in range(60):
    result = service.cv_sync2async_get_result({"req_key": req_key, "task_id": task_id})
    data = result.get("data", {})
    status = data.get("status")
    if status == "done":
        b64 = data.get("binary_data_base64") or []
        if not b64:
            raise SystemExit("任务完成但未返回图片数据")
        os.makedirs("images", exist_ok=True)
        name = datetime.now().strftime("%Y%m%d-%H%M%S") + ".png"
        path = os.path.join("images", name)
        with open(path, "wb") as f:
            f.write(base64.b64decode(b64[0]))
        print("图片已保存: " + path)
        break
    if status in ("failed", "error"):
        raise SystemExit("生图任务失败: " + str(data))
    print("等待中... (" + str(i + 1) + "/60)")
    time.sleep(5)
else:
    raise SystemExit("等待超时")
