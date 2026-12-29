# T41 R17 材质/纹理只读审计

- 本阶段只读打开 R16；未保存 Blend、未改几何、未改材质。
- Blender：5.3.1
- R16 SHA-256：ff062ee81c0be464d23c11dedce13785fdb7b501091f2a959855eedab0525f28
- 检查材质节点数：371
- 多图像节点材质数：0
- 存在未连接图像节点的材质数：0
- UV/切线风险候选网格数：8

## 多图像节点材质

## Blender 图像纹理节点

- T40_ATS_01_ats_wordmark_texture: 1 image nodes
  - Image Texture → Image_0; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T40_ATS_01_brand_text_texture: 1 image nodes
  - Image Texture → Image_11; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T40_ATS_01_lower_card_slot_label_text_texture: 1 image nodes
  - Image Texture → Image_7; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T40_ATS_01_lower_etc_text_texture: 1 image nodes
  - Image Texture → Image_9; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T40_ATS_01_lower_help_text_texture: 1 image nodes
  - Image Texture → Image_10; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T40_ATS_01_lower_reader_footer_left_texture: 1 image nodes
  - Image Texture → Image_8; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T40_ATS_01_upper_card_slot_label_text_texture: 1 image nodes
  - Image Texture → Image_3; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T40_ATS_01_upper_etc_text_texture: 1 image nodes
  - Image Texture → Image_5; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T40_ATS_01_upper_help_text_texture: 1 image nodes
  - Image Texture → Image_6; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T40_ATS_01_upper_reader_footer_left_texture: 1 image nodes
  - Image Texture → Image_4; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T40_ATS_01_upper_reader_header_text_texture: 1 image nodes
  - Image Texture → Image_2; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T40_screen_ui: 1 image nodes
  - Image Texture → Image_1; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T41_PBR_Decal_WHITE_01_front_brand_text_texture: 1 image nodes
  - Image Texture → Image_69; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T41_PBR_Decal_WHITE_01_lower_workstation_etc_label_texture: 1 image nodes
  - Image Texture → Image_64; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T41_PBR_Decal_WHITE_01_lower_workstation_help_text_texture: 1 image nodes
  - Image Texture → Image_63; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T41_PBR_Decal_WHITE_01_lower_workstation_qr_footer_texture: 1 image nodes
  - Image Texture → Image_67; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T41_PBR_Decal_WHITE_01_lower_workstation_qr_title_texture: 1 image nodes
  - Image Texture → Image_66; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T41_PBR_Decal_WHITE_01_upper_workstation_etc_label_texture: 1 image nodes
  - Image Texture → Image_58; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T41_PBR_Decal_WHITE_01_upper_workstation_help_text_texture: 1 image nodes
  - Image Texture → Image_57; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T41_PBR_Decal_WHITE_01_upper_workstation_qr_footer_texture: 1 image nodes
  - Image Texture → Image_61; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T41_PBR_Decal_WHITE_01_upper_workstation_qr_title_texture: 1 image nodes
  - Image Texture → Image_60; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T41_PBR_Decal_brand_decal_material: 1 image nodes
  - T41_R3_UserPhoto_BrandDecal → T41_R3_brand_logo_and_text; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T41_PBR_Decal_qr_3: 1 image nodes
  - Image Texture → Image_59; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T41_PBR_Decal_qr_7: 1 image nodes
  - Image Texture → Image_65; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T41_PBR_Decal_white_side_marking: 1 image nodes
  - Image Texture → Image_70; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color
- T41_PBR_Screen_UI_Emissive: 1 image nodes
  - Image Texture → Image_1; shader inputs=Principled BSDF.Alpha, Principled BSDF.Base Color, Principled BSDF.Emission Color

## GLB 导出绑定概况

- full_station: materials=371, textures=27, images=25, baseColorTexture materials=26, normalTexture materials=0
- robot: materials=35, textures=15, images=14, baseColorTexture materials=14, normalTexture materials=0

## UV/切线候选

- T41_R2_lower_workstation_screw_01 / T41_R2_lower_workstation_screw_01_Mesh：UV=1, polygons=26, zero UV area=0, tangent test=failed, error=Error: Tangent space can only be computed for tris/quads, aborting

- T41_R2_lower_workstation_screw_02 / T41_R2_lower_workstation_screw_02_Mesh：UV=1, polygons=26, zero UV area=0, tangent test=failed, error=Error: Tangent space can only be computed for tris/quads, aborting

- T41_R2_lower_workstation_screw_03 / T41_R2_lower_workstation_screw_03_Mesh：UV=1, polygons=26, zero UV area=0, tangent test=failed, error=Error: Tangent space can only be computed for tris/quads, aborting

- T41_R2_lower_workstation_screw_04 / T41_R2_lower_workstation_screw_04_Mesh：UV=1, polygons=26, zero UV area=0, tangent test=failed, error=Error: Tangent space can only be computed for tris/quads, aborting

- T41_R2_upper_workstation_screw_01 / T41_R2_upper_workstation_screw_01_Mesh：UV=1, polygons=26, zero UV area=0, tangent test=failed, error=Error: Tangent space can only be computed for tris/quads, aborting

- T41_R2_upper_workstation_screw_02 / T41_R2_upper_workstation_screw_02_Mesh：UV=1, polygons=26, zero UV area=0, tangent test=failed, error=Error: Tangent space can only be computed for tris/quads, aborting

- T41_R2_upper_workstation_screw_03 / T41_R2_upper_workstation_screw_03_Mesh：UV=1, polygons=26, zero UV area=0, tangent test=failed, error=Error: Tangent space can only be computed for tris/quads, aborting

- T41_R2_upper_workstation_screw_04 / T41_R2_upper_workstation_screw_04_Mesh：UV=1, polygons=26, zero UV area=0, tangent test=failed, error=Error: Tangent space can only be computed for tris/quads, aborting


## 下一步

Select only confirmed broken material graphs for isolated correction in R17b; retain R16 as immutable baseline.


## glTF 多 socket 警告解释

导出器源码 io_scene_gltf2/blender/exp/material/texture.py 第274行的警告条件是传入 shader socket 数量大于1，并不等价于材质中存在多张不同的 Image Texture。递归检查所有材质节点组后，26个图像材质各自只有一个 Image Texture 节点。相关机器人贴花节点同时连接 Base Color 和 Alpha；屏幕 UI 还连接 Emission。导出的 GLB 已保留对应 baseColorTexture、BLEND alphaMode 和屏幕 emissiveTexture。该警告是同一图像被多个着色输入复用时的提示，不能断开 Alpha 来消除，否则会破坏贴花透明边缘。

## 切线处理结论

8个螺钉网格的切线计算失败原因是 n-gon；临时 Triangulate modifier 可通过切线测试，但会把每个网格扩展到308个面。当前两份 GLB 均没有 normalTexture，因此不需要 tangent 属性。R17 GLB 的 tangent_attributes 均为0，未修改螺钉几何。
