import base64,hashlib,json,struct
from pathlib import Path
root=Path("D:/software/blender/projects")
out=root/"renders/T41_upper_interaction_sample_r02"
photo=root/"_T40_source/T40/source/user_photos/02_白色自助缴费终端/10_white_terminal_front.jpg"
front=out/"r02_installed.png"
detail=out/"r02_detail.png"
model=root/"models/T41_upper_interaction_sample_r02.blend"
screen=root/"models/T41_upper_screen_sample_r04.blend"
page=out/"T41_upper_interaction_sample_r02_review.html"
rp=root/"reports/T41_upper_interaction_sample_r02_review_page.json"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not page.exists() and not rp.exists()
assert sha(photo)=="045796cdfc2ff6993dd4298dac3a0c2352a65f1cc09536623ed7b98586b4f6c0"
assert sha(model)=="4ffd2f6c9c252a912da3d1d2dd8a14631ece7c8e510d3a9dad6f0ba8f12d6bf4"
assert sha(screen)=="fef329f946e7bd98569937838fdc0ff2006cee3fa2c31a72937e1943ad23c227"
for mode,p,dims in [("installed",front,(900,1200)),("detail",detail,(1300,1000))]:
 rec=json.loads((root/("reports/T41_upper_interaction_sample_r02_"+mode+"_render.json")).read_text(encoding="utf-8"))
 assert sha(p)==rec["sha256"] and struct.unpack(">II",p.read_bytes()[16:24])==dims
def uri(p,mime):return "data:"+mime+";base64,"+base64.b64encode(p.read_bytes()).decode("ascii")
doc="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>T41 上部交互区 R02 验收</title>
<style>*{box-sizing:border-box}body{margin:0;background:#f3f4f6;color:#20252c;font:16px/1.65 'Microsoft YaHei',sans-serif}main{max-width:1320px;margin:auto;padding:28px}header{border-bottom:1px solid #cbd0d6;padding:8px 0 16px}h1{font-size:28px;margin:0}h2{font-size:21px;margin:26px 0 10px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start}figure{margin:0;background:white;border:1px solid #d9dce1;border-radius:8px;overflow:hidden}figcaption{padding:10px 14px;font-weight:600}figure>img{display:block;width:100%;height:auto}.crop{position:relative;aspect-ratio:480/330;overflow:hidden;background:#ddd}.crop img{position:absolute;width:266.6667%;height:auto;left:-63.5417%;top:-146.9697%;max-width:none}.notes{background:white;border:1px solid #d9dce1;padding:16px 20px;margin-top:18px;border-radius:8px}small{color:#5b6572}@media(max-width:720px){main{padding:12px}.pair{grid-template-columns:1fr}}</style><main>
<header><small>T41 / 独立样件 · 上部交互区 R02</small><h1>投卡、ETC、电子发票扫码区验收</h1><p>待李总验收。只验收上部一组交互功能区，不包括已通过的上部屏幕、下部功能区及外壳。</p></header>
<h2>01　局部实物对照</h2><div class="pair"><figure><figcaption>实物｜原始照片10局部裁切</figcaption><div class="crop"><img src="PHOTO" alt="实物投卡 ETC 二维码局部"></div></figure><figure><figcaption>模型｜R02 真实 Cycles 近景</figcaption><img src="DETAIL" alt="R02 上部交互区近景"></figure></div>
<h2>02　装机正面对照</h2><div class="pair"><figure><figcaption>实物｜原始照片10</figcaption><img src="PHOTO" alt="机器人原始正面照片"></figure><figure><figcaption>模型｜R02 安装正面</figcaption><img src="FRONT" alt="R02 安装正面渲染"></figure></div>
<div class="notes"><h2 style="margin-top:0">验收重点</h2><ul><li>临时车牌标牌、黑色外框、三列功能面板的比例和位置。</li><li>投卡口的开口、黄色导向边、银灰外沿与求助按钮。</li><li>ETC圆形感应窗口、状态标识及电子发票扫码区域。</li><li>与已经验收的上部屏幕之间的安装关系。</li></ul><p>说明：本页使用本地保存的原始正面照片10及其裁切。最新聊天特写用于建模和内审，但未另行复制至工作站。二维码是非功能仿真图案；金属表面、ETC窗口细节及小字仍存在差异。尺寸按照片比例估算，未实测。其他区域未精修，不能据此判定整机已验收。</p><small>Cycles GPU / 64 samples。近景 1300×1000，安装正面 900×1200。图片内嵌，离线查看。模型 SHA-256：4ffd2f6c9c252a912da3d1d2dd8a14631ece7c8e510d3a9dad6f0ba8f12d6bf4</small></div></main></html>"""
doc=doc.replace("PHOTO",uri(photo,"image/jpeg")).replace("DETAIL",uri(detail,"image/png")).replace("FRONT",uri(front,"image/png"))
page.write_text(doc,encoding="utf-8")
rec={"status":"LOCAL_HTML_CREATED","path":str(page),"sha256":sha(page),"bytes":page.stat().st_size,"photo_sha256":sha(photo),"reference_crop_px":[305,485,480,330],"latest_chat_photo_not_copied":True,"detail_sha256":sha(detail),"installed_sha256":sha(front),"accepted_screen_sha256":sha(screen),"self_contained":True,"A02_started":False,"A03_started":False}
rp.write_text(json.dumps(rec,indent=2),encoding="utf-8");print("INTERACTION_REVIEW_PAGE",json.dumps(rec),flush=True)
