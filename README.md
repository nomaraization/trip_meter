# trip_meter

ROS 2のオドメトリから、ロボットが平面上を走った距離を計測します。周回や試走の終わりに区間を区切ると、総走行距離を保ったまま各区間の距離を比べられます。

## 動作環境

- Ubuntu 24.04 / ROS 2 Jazzy
- 実行にはパッケージに宣言したROS 2の依存関係が必要です。
- テストには `pytest` と `colcon` を使います。

## ノードと通信

ノード名は `trip_meter` です。距離の単位はメートルです。

| 名前 | 種類 | 型 | 内容 |
| --- | --- | --- | --- |
| `odom` | 購読 | `nav_msgs/msg/Odometry` | 位置の `x` と `y` を読みます。 |
| `trip_distance` | 配信 | `std_msgs/msg/Float64` | オドメトリを受け取るたびに総走行距離を配信します。 |
| `finish_lap` | サービス | `std_srvs/srv/Trigger` | 区間番号、区間距離、除外した位置飛びの回数を返し、次の区間を開始します。 |
| `reset_trip` | サービス | `std_srvs/srv/Trigger` | 総距離と区間の記録を初期化し、距離 `0.0` を配信します。 |

位置間の移動が起動時パラメーター `max_step_m`（既定値 `2.0`）を超えた場合、その移動は除外し、次の移動は新しい位置を基準に計算します。オドメトリの更新が遅い場合は、正常な移動を除外しないように値を調整してください。 `0.0` を指定すると上限なしになります。最初の位置、リセット直後の位置、座標フレームが変わった直後の位置は、新しい計測の基準になります。

## 実機なしで試す

パッケージをビルド済みのROS 2ワークスペースで、ワークスペースのルートを開き、各ターミナルから `source install/setup.bash` を実行します。例の `$` はプロンプトです。

ターミナル1でノードを起動します。

```bash
$ ros2 run trip_meter trip_meter
```

ターミナル2で総距離を表示します。

```bash
$ ros2 topic echo /trip_distance
```

ターミナル3で、位置を原点から1 m先へ更新します。

```bash
$ ros2 topic pub --once /odom nav_msgs/msg/Odometry '{header: {frame_id: odom}, pose: {pose: {position: {x: 0.0, y: 0.0}}}}'
$ ros2 topic pub --once /odom nav_msgs/msg/Odometry '{header: {frame_id: odom}, pose: {pose: {position: {x: 1.0, y: 0.0}}}}'
$ ros2 service call /finish_lap std_srvs/srv/Trigger '{}'
```

ターミナル2には `data: 1.0` が表示され、サービス応答のメッセージは `lap=1 distance_m=1.000 rejected_steps=0` になります。最初から測る場合は、ターミナル3で `ros2 service call /reset_trip std_srvs/srv/Trigger '{}'` を実行します。

## テスト

パッケージを `src/trip_meter` に置いた場合は、ワークスペースのルートで次を実行します。

```bash
$ source install/setup.bash
$ python3 -m pytest -v src/trip_meter/test
```

GitHub Actionsの設定はROS 2 Jazzy環境で、距離計算、区間の切り替え、位置飛び、リセットとROS 2通信をテストします。

## ライセンス

[BSD 3-Clause License](LICENSE)

Copyright © 2026 Shuji Togawa
