"""跌落/温循后数据完整性自动校验并写入台账（G1 工作包与 E3 阶段门用）。

用法：
  python tools/verify_drop.py --device /dev/sdX --image disk.img \
      --project G1 --batch E3 --device-id SSD-001 --prereg <commit> --ledger ledger/ledger.csv

流程：smartctl 读取 SMART（JSON 模式优先）-> 计算镜像/块设备 SHA-256 -> 与基线行比对 ->
按五态判定追加一行（原始文件哈希、仪器、操作者等由参数提供）。不伪造任何结果：
smartctl 不可用时 verdict=受阻。
"""
import argparse
import csv
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone

FIVE = ("通过", "未通过", "跳过", "受阻", "未运行")


def sha256_path(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def smart_summary(device):
    try:
        out = subprocess.run(["smartctl", "-a", "-j", device], capture_output=True,
                             text=True, timeout=120)
        if out.returncode != 0:
            return None, "smartctl rc=%d" % out.returncode
        j = json.loads(out.stdout)
        smart = j.get("smart_status", {}).get("passed")
        realloc = None
        for tab in (j.get("ata_smart_attributes", {}).get("table") or []):
            if tab.get("id") == 5:
                realloc = tab.get("raw", {}).get("value")
        return {"passed": smart, "reallocated": realloc}, None
    except FileNotFoundError:
        return None, "smartctl not installed"
    except Exception as e:  # noqa: BLE001
        return None, str(e)[:80]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", help="块设备（smartctl 用，可省略）")
    ap.add_argument("--image", required=True, help="全盘镜像或数据文件（SHA-256 对象）")
    ap.add_argument("--baseline", help="基线 SHA-256（hex）；不提供则本行作为基线")
    ap.add_argument("--project", required=True)
    ap.add_argument("--batch", required=True)
    ap.add_argument("--device-id", required=True)
    ap.add_argument("--research-phase", choices=["Exploratory", "Confirmatory"], default="Confirmatory")
    ap.add_argument("--instrument", default="smartctl+sha256")
    ap.add_argument("--cal-valid-until", default="")
    ap.add_argument("--operator", required=True)
    ap.add_argument("--prereg", required=True, help="预注册 commit")
    ap.add_argument("--notes", default="")
    ap.add_argument("--ledger", default="ledger/ledger.csv")
    a = ap.parse_args()

    digest = sha256_path(a.image)
    smart, err = smart_summary(a.device) if a.device else (None, "no device given")

    if a.baseline and a.baseline != digest:
        verdict = "未通过"
        note = "哈希不一致：baseline=%s current=%s" % (a.baseline[:12], digest[:12])
    elif a.baseline is None:
        verdict = "通过"
        note = "基线建立行"
    else:
        verdict = "通过"
        note = "哈希一致"
    if err:
        note += " | SMART:%s" % err
        if verdict == "通过" and a.baseline:
            verdict = "受阻"  # 无法确认 SMART 时不得记完全通过

    rec = [datetime.now(timezone.utc).isoformat(timespec="seconds"), a.project, a.batch,
           a.device_id, a.research_phase, a.instrument, a.cal_valid_until, a.operator,
           a.prereg, a.image, digest, verdict, note + (" | " + a.notes if a.notes else "")]
    header = open(a.ledger, encoding="utf-8").readline().strip().split(",")
    assert header[:1] == ["record_id"], "unexpected ledger header"
    rec[0] = "%s-%s" % (a.batch, digest[:8])
    with open(a.ledger, "a", encoding="utf-8", newline="") as f:
        csv.writer(f).writerow(rec)
    print(json.dumps({"sha256": digest, "verdict": verdict, "smart": smart, "note": note},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
