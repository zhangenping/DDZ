# Phase C · 本地玩法验收

## 怎么玩（预览）

1. Creator 打开 `Lobby.scene`，▶ 预览（`GameRoot` 需能挂上 `LobbyView`，见 `挂载脚本.md`）。
2. 点 **经典斗** 进对局。
3. 自动发牌：你是地主（含 3 张底牌），先出。
4. **点手牌** 选中（上移）→ **出牌**；跟牌时可 **不出**；**提示** 自动选一组。
5. 上下家 AI 约 0.7s 后行动；有人手牌出完弹出胜负 Toast。
6. 右上角关闭回大厅。

## 已实现文件

- 规则：`assets/scripts/game/*`
- UI：`TableGameController` / `HandController` / `CardNode`
- 文档：`玩法逻辑.md`、`服务器接口.md`

## 手牌 UI（与设计稿对齐）

- 尺寸 **180×252**，重叠步进 **68**（`layout.json`）
- 落位 `y≈726`；选中上移 **44px**
- 牌面：模块拼合烘焙图 `assets/resources/cards/hand|play/`（重烘焙：`python tools/bake_card_sprites.py`）
- 排序：大→小（左→右），右侧牌在上层

## 已知简化（后续可补）

- 跳过叫分流程（固定 seat0 地主）。
- AI 很弱（提示算法级别）。
- 左右家不出细排出牌动画，仅 Toast + 中间出牌区。

