# 第三方内容与许可边界

OpenVSP 原软件及其适用的修改遵循根目录 `LICENSE` 所载 NASA Open Source Agreement
1.3。该声明不把独立第三方库、字体或社区示例重新许可为 NOSA。

## 第三方库与字体

上游依赖、随附库和字体保留各自版权与许可证。根目录 `README.md` 的依赖说明、各依赖
目录中的原许可文件，以及原生构建按需要附带的第三方许可说明共同给出归属；本文件不
取代这些原文。仅把文件放入同一个 ZIP，不改变第三方内容原有的许可。

## 额外社区整机模型

源码目录 `examples/Complete_Aircraft`（安装包中的
`Official_Examples/Complete_Aircraft`）是另行汇集的模型，不全是 OpenVSP 原作者作品。
模型文件没有因规范化文件名而改变内容。逐文件作者、来源 URL 与 SHA-256 见该目录的
`SOURCES_AND_LICENSES.md`。

| 文件 | 来源记录中的作者 | 来源记录中的许可 |
|---|---|---|
| `NASA_X-57_Maxwell_Simplified_CRM_v4.4.1.vsp3` | Brandon Litherland | No Rights Reserved / CC0 |
| `NASA_N2A_Hybrid_Wing_Body.vsp3` | Farhan Malik | No Rights Reserved / CC0 |
| `Community_Vans_RV-12.vsp3` | Mathieu | No Rights Reserved / CC0 |
| `NASA_Six-Passenger_Tiltwing_UAM.vsp3` | Siena Whiteside | No Rights Reserved / CC0 |
| `Uber_eCRM-002_Lift-Plus-Cruise.vsp3` | Ian Villa | No Rights Reserved / CC0 |

模型目录内的来源记录标注上述五份模型使用 [CC0](https://creativecommons.org/publicdomain/zero/1.0/)。
旧版收录的 F/A-18C、Joby S4 和 Kitty Hawk Heaviside 的 CC BY-SA 许可版本未确认，本版不再分发。
制造商名称、商标及机型名称仅用于识别原型。
