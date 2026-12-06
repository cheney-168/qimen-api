from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from lunar_python import Solar
import datetime

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

PALACE = {1:"坎",2:"坤",3:"震",4:"巽",5:"中",6:"乾",7:"兑",8:"艮",9:"离"}
STAR = {1:"天蓬",2:"天芮",3:"天冲",4:"天辅",5:"天禽",6:"天心",7:"天柱",8:"天任",9:"天英"}
DOOR = {1:"休门",2:"死门",3:"伤门",4:"杜门",6:"开门",7:"惊门",8:"生门",9:"景门"}
GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
LIUYI = "戊己庚辛壬癸丁丙乙"

JIEQI_JU = {
 "冬至":("阳",1,7,4),"小寒":("阳",2,8,5),"大寒":("阳",3,9,6),
 "立春":("阳",8,5,2),"雨水":("阳",9,6,3),"惊蛰":("阳",1,7,4),
 "春分":("阳",3,9,6),"清明":("阳",4,1,7),"谷雨":("阳",5,2,8),
 "立夏":("阳",4,1,7),"小满":("阳",5,2,8),"芒种":("阳",6,3,9),
 "夏至":("阴",9,3,6),"小暑":("阴",8,2,5),"大暑":("阴",7,1,4),
 "立秋":("阴",2,5,8),"处暑":("阴",1,4,7),"白露":("阴",9,3,6),
 "秋分":("阴",7,1,4),"寒露":("阴",6,9,3),"霜降":("阴",5,8,2),
 "立冬":("阴",6,9,3),"小雪":("阴",5,8,2),"大雪":("阴",4,7,1),
}
KONG = {0:"戌亥",10:"申酉",20:"午未",30:"辰巳",40:"寅卯",50:"子丑"}
PALACE_ZHI = {1:"子",2:"未申",3:"卯",4:"辰巳",5:"",6:"戌亥",7:"酉",8:"丑寅",9:"午"}
MA = {8:"寅",0:"寅",4:"寅",2:"申",6:"申",10:"申",5:"亥",9:"亥",1:"亥",11:"巳",3:"巳",7:"巳"}
ORBIT = [1, 8, 3, 4, 9, 2, 7, 6]

def _60(gan, zhi):
    g, z = GAN.index(gan), ZHI.index(zhi)
    for i in range(60):
        if i % 10 == g and i % 12 == z: return i
    return -1

def build_chart(y, m, d, h, mi, gender="男"):
    solar = Solar.fromYmdHms(y, m, d, h, mi, 0)
    lunar = solar.getLunar()
    sizhu = (lunar.getYearInGanZhi(), lunar.getMonthInGanZhi(), lunar.getDayInGanZhi(), lunar.getTimeInGanZhi())

    try:
        jq = lunar.getPrevJieQi(True).getName()
    except Exception:
        jq = "冬至"
    if jq not in JIEQI_JU:
        for k in JIEQI_JU:
            if k in jq: jq = k; break
        else: jq = "冬至"

    dg, dz = GAN.index(lunar.getDayGan()), ZHI.index(lunar.getDayZhi())
    dist = dg % 5
    futou_zhi = (dz - dist) % 12
    if futou_zhi in (0, 6, 3, 9): yuan = 0
    elif futou_zhi in (2, 8, 5, 11): yuan = 1
    else: yuan = 2

    dun, j1, j2, j3 = JIEQI_JU[jq]
    ju = [j1, j2, j3][yuan]

    seq = list(range(1, 10)) if dun == "阳" else list(range(9, 0, -1))
    start = seq.index(ju)
    dipan = {seq[(start + i) % 9]: g for i, g in enumerate(LIUYI)}

    tg_name, tz_name = lunar.getTimeGan(), lunar.getTimeZhi()
    t60 = _60(tg_name, tz_name)
    xs = t60 - (t60 % 10)
    xun_liuyi = "戊己庚辛壬癸"[xs // 10]
    
    zhifu_gong = next(p for p, g in dipan.items() if g == xun_liuyi)
    zhishi_gong = zhifu_gong if zhifu_gong != 5 else 2
    zhifu_star = STAR[zhifu_gong]
    zhishi_door = DOOR.get(zhishi_gong, "死门")

    tg_for_pan = xun_liuyi if tg_name == "甲" else tg_name
    target_gong = next((p for p, g in dipan.items() if g == tg_for_pan), zhifu_gong)
    if target_gong == 5: target_gong = 2

    star_home = {1:"天蓬",8:"天任",3:"天冲",4:"天辅",9:"天英",2:"天芮",7:"天柱",6:"天心"}
    zf_idx, tg_idx = ORBIT.index(zhifu_gong if zhifu_gong != 5 else 2), ORBIT.index(target_gong)
    star_shift = (tg_idx - zf_idx) % 8 if dun == "阳" else (zf_idx - tg_idx) % 8

    star_pan, tianpan = {}, {}
    for i, home in enumerate(ORBIT):
        new_gong = ORBIT[(i + star_shift) % 8] if dun == "阳" else ORBIT[(i - star_shift) % 8]
        star_pan[new_gong] = star_home[home]
        tianpan[new_gong] = dipan[home]
    
    rui_gong = [k for k, v in star_pan.items() if v == "天芮"][0]
    if dipan.get(5):
        tianpan[rui_gong] = f"{tianpan[rui_gong]}---{dipan[5]}"
    star_pan[rui_gong] = "芮禽"
    star_pan[5], tianpan[5] = "天禽", ""

    door_home = {1:"休门",8:"生门",3:"伤门",4:"杜门",9:"景门",2:"死门",7:"惊门",6:"开门"}
    door_step = t60 - xs
    door_seq = [1, 2, 3, 4, 6, 7, 8, 9]
    si = door_seq.index(zhishi_gong)
    ti = (si + door_step) % 8 if dun == "阳" else (si - door_step) % 8
    ns_idx = ORBIT.index(door_seq[ti])
    door_shift = (ns_idx - ORBIT.index(zhishi_gong)) % 8

    door_pan = {ORBIT[(i + door_shift) % 8]: door_home[home] for i, home in enumerate(ORBIT)}
    door_pan[5] = "—"

    shen_names = ["值符","腾蛇","太阴","六合","白虎","玄武","九地","九天"]
    shen_pan = {}
    for i, name in enumerate(shen_names):
        p = ORBIT[(ORBIT.index(target_gong) + i) % 8] if dun == "阳" else ORBIT[(ORBIT.index(target_gong) - i) % 8]
        shen_pan[p] = name
    shen_pan[5] = ""

    kong, ma = KONG[xs], MA[ZHI.index(tz_name)]

    # === 直接拼装大模型能直接用的字符串 ===
    sizhu_str = f"年:{sizhu[0]}, 月:{sizhu[1]}, 日:{sizhu[2]}, 时:{sizhu[3]}"
    jiugong_str = ""
    for p in range(1, 10):
        kw = "是" if set(PALACE_ZHI[p]) & set(kong) else "否"
        jiugong_str += f"[{PALACE[p]}{p}宫] 天盘:{tianpan.get(p, '')}, 地盘:{dipan.get(p, '')}, 星:{star_pan.get(p, '')}, 门:{door_pan.get(p, '—')}, 神:{shen_pan.get(p, '')}, 空亡:{kw}; "

    return {
        "sizhu_str": sizhu_str,
        "jiugong_str": jiugong_str,
        "jieqi": jq, "yuan": ["上元","中元","下元"][yuan], "yinyangdun": dun + "遁", 
        "jushu": f"{dun}遁{ju}局", "zhifu": zhifu_star, "zhishi": zhishi_door, "xunshou": f"甲{xun_liuyi}",
        "kongwang": kong, "maxing": ma, "qiucerengxingbie": gender
    }

@app.get("/qimen")
def qimen(datetime_str: str, gender: str = "男"):
    try:
        dt = datetime_str.replace("T", " ").strip()
        date_part, time_part = dt.split(" ")[0], dt.split(" ")[1]
        y, m, d = map(int, date_part.split("-"))
        hh, mm = map(int, time_part.split(":"))
        return build_chart(y, m, d, hh, mm, gender)
    except Exception as e:
        return {"error": f"排盘失败: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
