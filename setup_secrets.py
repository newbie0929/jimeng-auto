import os
import subprocess
import sys

here = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(here, "jimeng_keys.env")
repo = "newbie0929/jimeng-auto"


def read_env(path):
    vals = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            vals[key.strip()] = value.strip()
    return vals


def check(only_check=False):
    vals = read_env(env_path)
    ak = vals.get("VOLC_ACCESS_KEY_ID", "")
    sk = vals.get("VOLC_ACCESS_KEY_SECRET", "")
    if not ak or "在这里填" in ak or not sk or "在这里填" in sk:
        print("请先在 jimeng_keys.env 里填入真实的 AK 和 SK")
        return False
    if only_check:
        print("密钥文件读取正常")
        return True
    for name, value in (
        ("VOLC_ACCESS_KEY_ID", ak),
        ("VOLC_ACCESS_KEY_SECRET", sk),
    ):
        subprocess.run(
            ["gh", "secret", "set", name, "--repo", repo],
            input=value.encode("utf-8"),
            check=True,
        )
        print("已写入 " + name)
    return True


if __name__ == "__main__":
    ok = False
    try:
        ok = check(only_check="--check" in sys.argv)
    except Exception as exc:
        print("出错: " + str(exc))
    sys.exit(0 if ok else 1)
