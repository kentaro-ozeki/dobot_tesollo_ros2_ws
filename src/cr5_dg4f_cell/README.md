# cr5_dg4f_cell

CR5 / nova2 / nova5 (DOBOT) と DG4F の統合パッケージです。

## 1. 連続動作ノード

`dobot_bringup_v3` と `dg4f_driver` を同時起動し、DOBOT の `MovJ` 往復 + DG4F 開閉を無限ループします。

```bash
ros2 launch cr5_dg4f_cell cr5_dg4f_continuous.launch.py \
  dobot_ip:=192.168.5.1 \
  dg4f_ip:=169.254.186.72
```

補足:

- 実機CR5を使う: `use_dobot_mock:=false` (既定)
- CR5未接続で確認: `use_dobot_mock:=true`
- 機種指定: `dobot_type:=cr5|nova2|nova5` (既定: `cr5`)
- 実機DG4Fを使う: `use_dg4f_mock:=false` (既定)
- DG4Fモックで確認: `use_dg4f_mock:=true`
- DG4F joint_statesをMoveIt/RVizへ反映: `relay_dg4f_joint_states:=true` (既定)
- コントローラ名が異なる環境: `dg4f_controller_name:=delto_controller`

nova2 / nova5 を使う場合:

```bash
ros2 launch cr5_dg4f_cell cr5_dg4f_continuous.launch.py dobot_type:=nova2
ros2 launch cr5_dg4f_cell cr5_dg4f_continuous.launch.py dobot_type:=nova5
```

または専用 wrapper:

```bash
ros2 launch cr5_dg4f_cell nova2_dg4f_continuous.launch.py
ros2 launch cr5_dg4f_cell nova5_dg4f_continuous.launch.py
```

実機未接続で「とりあえず動作確認」する場合:

```bash
ros2 launch cr5_dg4f_cell cr5_dg4f_continuous.launch.py \
  use_dobot_mock:=true \
  use_dg4f_mock:=true
```

## 2. 合成URDF

`urdf/cr5_dg4f.urdf.xacro`
`urdf/nova2_dg4f.urdf.xacro`
`urdf/nova5_dg4f.urdf.xacro`

既定の取付位置は「J6軸の根元」(Link5基準) です。

- MoveIt 向け (軽量表示): `use_gazebo_model:=false`
- Gazebo 向け (CRAモデル): `use_gazebo_model:=true`

例:

```bash
xacro $(ros2 pkg prefix cr5_dg4f_cell)/share/cr5_dg4f_cell/urdf/cr5_dg4f.urdf.xacro use_gazebo_model:=false
xacro $(ros2 pkg prefix cr5_dg4f_cell)/share/cr5_dg4f_cell/urdf/nova2_dg4f.urdf.xacro use_gazebo_model:=false
xacro $(ros2 pkg prefix cr5_dg4f_cell)/share/cr5_dg4f_cell/urdf/nova5_dg4f.urdf.xacro use_gazebo_model:=false
```

取付位置を調整する場合は `mount_xyz` / `mount_rpy` を指定してください。

数mmのZ補正例:

```bash
ros2 launch cr5_dg4f_cell cr5_dg4f_moveit_mock.launch.py mount_xyz:='0 0.105 0.002'
ros2 launch cr5_dg4f_cell nova2_dg4f_moveit_mock.launch.py mount_xyz:='0 0.088004 -0.001'
ros2 launch cr5_dg4f_cell nova5_dg4f_moveit_mock.launch.py mount_xyz:='0 0.088328 0.001'
```

## 3. Gazebo起動

```bash
ros2 launch cr5_dg4f_cell cr5_dg4f_gazebo.launch.py
ros2 launch cr5_dg4f_cell nova2_dg4f_gazebo.launch.py
ros2 launch cr5_dg4f_cell nova5_dg4f_gazebo.launch.py
```

## 4. MoveIt起動 (CR5側パッケージ)

以下を追加済み:

- `cr5_moveit/config/cr5_dg4f_robot.urdf.xacro`
- `cr5_moveit/launch/dobot_moveit_dg4f.launch.py`

```bash
ros2 launch cr5_moveit dobot_moveit_dg4f.launch.py
ros2 launch nova2_moveit dobot_moveit_dg4f.launch.py
ros2 launch nova5_moveit dobot_moveit_dg4f.launch.py
```

## 5. 実機なし MoveIt プランニング確認

実機未接続で MoveIt のプラン生成を確認する場合:

```bash
ros2 launch cr5_dg4f_cell cr5_dg4f_moveit_mock.launch.py
ros2 launch cr5_dg4f_cell nova2_dg4f_moveit_mock.launch.py
ros2 launch cr5_dg4f_cell nova5_dg4f_moveit_mock.launch.py
```

この launch は次を既定で有効にします。

- `use_joint_state_publisher_gui:=true` (/joint_states をGUIから供給)
- `allow_trajectory_execution:=false` (実行せずプランのみ)
- `use_sim_time:=false` (実時間)

必要なら実行有効化:

```bash
ros2 launch cr5_dg4f_cell cr5_dg4f_moveit_mock.launch.py allow_trajectory_execution:=true
ros2 launch cr5_dg4f_cell nova2_dg4f_moveit_mock.launch.py allow_trajectory_execution:=true
ros2 launch cr5_dg4f_cell nova5_dg4f_moveit_mock.launch.py allow_trajectory_execution:=true
```

RViz MotionPlanning の `Planning Group` は以下を選択できます。

- CR5: `cr5_group`, `dg4f_group`, `cr5_dg4f_group`
- nova2: `nova2_group`, `dg4f_group`, `nova2_dg4f_group`
- nova5: `nova5_group`, `dg4f_group`, `nova5_dg4f_group`

`*_dg4f_group` はアーム6軸 + DG4F 20軸 = 合計26 joints です。

## 6. DG3F-M 版 (cr5/nova2/nova5)

`dg4f` と同じ構成で `dg3f_m` 版も追加済みです。

MoveIt起動:

```bash
ros2 launch cr5_moveit dobot_moveit_dg3f_m.launch.py
ros2 launch nova2_moveit dobot_moveit_dg3f_m.launch.py
ros2 launch nova5_moveit dobot_moveit_dg3f_m.launch.py
```

実機なし MoveIt プラン確認:

```bash
ros2 launch cr5_dg4f_cell cr5_dg3f_m_moveit_mock.launch.py
ros2 launch cr5_dg4f_cell nova2_dg3f_m_moveit_mock.launch.py
ros2 launch cr5_dg4f_cell nova5_dg3f_m_moveit_mock.launch.py
```

Gazebo表示:

```bash
ros2 launch cr5_dg4f_cell cr5_dg3f_m_gazebo.launch.py
ros2 launch cr5_dg4f_cell nova2_dg3f_m_gazebo.launch.py
ros2 launch cr5_dg4f_cell nova5_dg3f_m_gazebo.launch.py
```

連続動作 (DOBOT往復 + DG3F-M開閉):

```bash
ros2 launch cr5_dg4f_cell cr5_dg3f_m_continuous.launch.py
ros2 launch cr5_dg4f_cell nova2_dg3f_m_continuous.launch.py
ros2 launch cr5_dg4f_cell nova5_dg3f_m_continuous.launch.py
```

実機未接続で確認:

```bash
ros2 launch cr5_dg4f_cell cr5_dg3f_m_continuous.launch.py \
  use_dobot_mock:=true \
  use_dg3f_m_mock:=true
```

RViz MotionPlanning の `Planning Group`:

- CR5: `cr5_group`, `dg3f_m_group`, `cr5_dg3f_m_group`
- nova2: `nova2_group`, `dg3f_m_group`, `nova2_dg3f_m_group`
- nova5: `nova5_group`, `dg3f_m_group`, `nova5_dg3f_m_group`

`*_dg3f_m_group` はアーム6軸 + DG3F-M 12軸 = 合計18 joints です。
