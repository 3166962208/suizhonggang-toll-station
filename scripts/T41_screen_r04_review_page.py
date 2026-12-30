import base64, hashlib, json, html, struct
from pathlib import Path
root=Path("D:/software/blender/projects")
out=root/"renders/T41_upper_screen_sample_r04"
photo=root/"_T40_source/T40/source/user_photos/02_白色自助缴费终端/10_white_terminal_front.jpg"
front=out/"r04_installed_front.png"
detail=out/"r04_closeup_final.png"
model=root/"models/T41_upper_screen_sample_r04.blend"
page=out/"T41_upper_screen_sample_r04_review.html"
report=root/"reports/T41_upper_screen_sample_r04_review_page.json"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not page.exists() and not report.exists()
assert sha(model)=="fef329f946e7bd98569937838fdc0ff2006cee3fa2c31a72937e1943ad23c227"
for mode,p,dims in [("installed",front,(900,1200)),("detail",detail,(1200,900))]:
    rec=json.loads((root/("reports/T41_upper_screen_sample_r04_"+mode+"_render.json")).read_text(encoding="utf-8"))
    assert sha(p)==rec["sha256"]
    assert struct.unpack(">II",p.read_bytes()[16:24])==dims
def uri(p,mime):
    return "data:"+mime+";base64,"+base64.b64encode(p.read_bytes()).decode("ascii")
p=uri(photo,"image/jpeg"); f=uri(front,"image/png"); d=uri(detail,"image/png")
doc="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>T41 上部屏幕 R04 样件验收</title><style>
*{box-sizing:border-box}body{margin:0;background:#f3f4f6;color:#20252c;font:16px/1.65 'Microsoft YaHei',sans-serif}main{max-width:1250px;margin:auto;padding:28px}header{padding:8px 0 20px;border-bottom:1px solid #cbd0d6}h1{font-size:28px;margin:0}h2{font-size:21px;margin:26px 0 10px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:16px}figure{margin:0;background:white;border:1px solid #d9dce1;border-radius:8px;overflow:hidden}figcaption{padding:10px 14px;font-weight:600}figure>img{display:block;width:100%;height:auto} .crop{position:relative;aspect-ratio:425/285;overflow:hidden;background:#ddd}.crop img{position:absolute;width:301.17647%;height:auto;left:-83.52941%;top:-77.19298%;max-width:none}.notes{background:white;border:1px solid #d9dce1;padding:16px 20px;margin-top:18px;border-radius:8px}small{color:#5b6572} @media(max-width:720px){main{padding:12px}.pair{grid-template-columns:1fr}}
</style><main><header><small>T41 / A01_R07 · 独立样件 · R04</small><h1>上部屏幕实物对照验收</h1><p>待李总确认。仅验收上屏幕玻璃、边框、显示内容及安装效果；其他部件维持原基线，不属于此次验收范围。</p></header>
<h2>01　整机正面安装对照</h2><div class="pair"><figure><figcaption>实物｜原始照片 10</figcaption><img src="PHOTO" alt="实物原始照片"></figure><figure><figcaption>模型｜R04 实际 Cycles 渲染</figcaption><img src="FRONT" alt="R04 安装正面"></figure></div>
<h2>02　上部屏幕局部对照</h2><div class="pair"><figure><figcaption>实物｜原始照片局部裁切</figcaption><div class="crop"><img src="PHOTO" alt="实物上部屏幕裁切"></div></figure><figure><figcaption>模型｜R04 独立近景</figcaption><img src="DETAIL" alt="R04 上部屏幕近景"></figure></div>
<div class="notes"><h2 style="margin-top:0">验收重点</h2><ul><li>边框宽度、矩形轮廓及圆角是否接近实物。</li><li>玻璃反射是否自然，显示内容是否清晰，无明显白雾。</li><li>蓝色外区、浅色中心区及文字布局是否合理。</li><li>装回机器人后的比例、位置及外观协调性。</li></ul><p>限制：尺寸为照片比例估算，色调、左下圆形细节和车辆图标尚非精确复刻。原图与模型光照、视角不同。此页不是整机验收，不代表 A01 或 A02 通过。</p><small>模型 SHA-256：fef329f946e7bd98569937838fdc0ff2006cee3fa2c31a72937e1943ad23c227<br>安装图：900 × 1200；近景：1200 × 900；Cycles GPU，64 samples。<br>页面内嵌原始照片和真实渲染，离线可查看。</small></div></main></html>"""
doc=doc.replace("PHOTO",p).replace("FRONT",f).replace("DETAIL",d)
page.write_text(doc,encoding="utf-8")
result={"status":"LOCAL_HTML_CREATED","path":str(page),"sha256":sha(page),"bytes":page.stat().st_size,"photo_sha256":sha(photo),"installed_sha256":sha(front),"detail_sha256":sha(detail),"self_contained":True,"A02_started":False}
report.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print("R04_REVIEW_PAGE",json.dumps(result,ensure_ascii=False),flush=True)
