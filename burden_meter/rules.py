"""Transparent scoring rules. Every point traces to a quoted fragment."""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Hit:
    dimension: str
    points: int
    evidence: str
    reason: str


# (pattern, points, reason) per dimension; a pattern counts once per notice
# unless its points are marked repeatable by a trailing "*".
RULES: dict[str, list[tuple[str, int, str]]] = {
    "duplicate": [
        (r"重复填报|重复录入|再次填报|重新填报", 8, "明确要求重复填报"),
        (r"同时(在|通过|登录).{0,12}(系统|平台|小程序|APP|app)", 6, "同一事项多系统填报"),
        (r"另行(填报|报送|上报|提交)", 5, "另行再报一份"),
        (r"(纸质|电子)(版|件)?.{0,6}(和|及|与).{0,4}(纸质|电子)", 5, "纸电双份"),
        (r"一式[两三四五]份", 4, "多份报送"),
        (r"已(报送|上报|提交).{0,10}(再次|重新|补充)", 6, "已报过又要再报"),
        (r"台账.{0,8}(和|及).{0,8}(系统|平台)", 5, "台账与系统双轨"),
    ],
    "systems": [
        (r"(登录|进入|打开).{0,10}(系统|平台|小程序|APP|app|网站)", 4, "需登录系统操作"),
        (r"(微信群|钉钉群|QQ群|企业微信|OA|oa系统)", 3, "群内接龙/反馈"),
        (r"(扫码|二维码).{0,8}(填报|填写|签到|打卡)", 4, "扫码填报"),
        (r"(邮箱|邮件).{0,6}(报送|发送|反馈)", 2, "邮件报送"),
        (r"下载.{0,8}(APP|app|客户端|软件)", 6, "需另装软件"),
        (r"(账号|密码|验证码).{0,8}(登录|验证)", 3, "账号验证摩擦"),
    ],
    "trace": [
        (r"截图", 5, "截图留痕"),
        (r"(拍照|照片).{0,8}(上传|报送|留存|证明)", 5, "拍照留痕"),
        (r"(签到|打卡|定位|水印相机)", 6, "签到/定位留痕"),
        (r"学习(记录|时长|积分|强国)", 5, "学习留痕"),
        (r"(留痕|痕迹|过程性材料|佐证材料)", 6, "明确留痕要求"),
        (r"(阅读|浏览).{0,6}(记录|截图|证明)", 5, "阅读留痕"),
        (r"转发.{0,6}(朋友圈|群)", 4, "转发留痕"),
    ],
    "format": [
        (r"盖章", 4, "盖章要求"),
        (r"(签字|签名|手写)", 3, "签字要求"),
        (r"(PDF|pdf).{0,10}(Excel|excel|Word|word)", 4, "多格式各一份"),
        (r"命名(格式|规则|为)|文件名.{0,6}(格式|规范)", 4, "文件命名规则"),
        (r"(模板|表样).{0,8}(不得|严禁|禁止).{0,6}(修改|调整|增删)", 4, "模板不可改"),
        (r"(扫描件|复印件).{0,6}(清晰|彩色)", 3, "扫描质量要求"),
        (r"字体|字号|行距|页边距", 3, "排版细则"),
    ],
}

DIMENSION_NAMES = {
    "duplicate": "重复填报",
    "systems": "系统跳转",
    "trace": "留痕要求",
    "deadline": "时限压力",
    "format": "格式折腾",
}


def score_rules(text: str) -> list[Hit]:
    hits: list[Hit] = []
    for dimension, rules in RULES.items():
        for pattern, points, reason in rules:
            m = re.search(pattern, text)
            if m:
                start = max(0, m.start() - 8)
                evidence = text[start:m.end() + 8].replace("\n", " ")
                hits.append(Hit(dimension, points, evidence, reason))
    return hits
