#!/bin/sh
# Pobiera scenę SO-101 (lerobot/so101-tabletop-mujoco, Apache-2.0) przypiętą do commita do data/so101_tabletop (poza gitem).
# env.py jest pobierane tylko do wglądu; nic z tego repozytorium nie jest uruchamiane.
set -e
SHA=e68145d8bd793c27fa2c13e31369a616895c5acb
D="$(dirname "$0")/../../data/so101_tabletop"
mkdir -p "$D" && cd "$D"
A="base_motor_holder_so101_v1 base_so101_v2 motor_holder_so101_base_v1 motor_holder_so101_wrist_v1 moving_jaw_so101_gripper_part0_v1 moving_jaw_so101_gripper_part1_v1 moving_jaw_so101_gripper_v1 moving_jaw_so101_v1 rotation_pitch_so101_v1 sts3215_03a_no_horn_v1 sts3215_03a_v1 under_arm_so101_v1 upper_arm_so101_v1 waveshare_mounting_plate_so101_v2 wrist_roll_follower_so101_camera_mount wrist_roll_follower_so101_gripper_part0_v1 wrist_roll_follower_so101_gripper_v1 wrist_roll_follower_so101_v1 wrist_roll_pitch_so101_v2"
for f in README.md env.py requirements.txt media/cameras.png textures/wood.png so101_tabletop.xml robotstudio_so101/CHANGELOG.md robotstudio_so101/LICENSE robotstudio_so101/README.md robotstudio_so101/so101.xml $(for a in $A; do echo robotstudio_so101/assets/$a.stl; done); do
  mkdir -p "$(dirname "$f")"; curl -sfL -o "$f" "https://huggingface.co/lerobot/so101-tabletop-mujoco/resolve/$SHA/$f"
done
echo $SHA > SHA.txt
shasum -a 256 -c <<SUMS
473aa8ee86261597f2f0dc9b33f7989a242074b64ee8c811441bb2e4acc53e2c  so101_tabletop.xml
982c02c027ec0c62d3459d0a6eb00dfb7dc13a451992e72ce99addc71f209805  robotstudio_so101/so101.xml
0261fbd9a4bb57109f58fe5b9fc9c46930d1f6f8f450ff5cb4fd65c4cc3cc367  env.py
SUMS
