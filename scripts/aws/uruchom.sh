#!/bin/zsh
# E14 na AWS (us-east-1, g6.8xlarge). NIE URUCHAMIAĆ bez „tak” użytkownika dla konkretnego kroku i ceny.
#   uruchom.sh bench   → maszyna z bezpiecznikiem 120 min (pomiar skalowania 1/4/8 komórek)
#   uruchom.sh glowny  → maszyna z bezpiecznikiem LIMIT_GLOWNY min (bieg główny)
#   uruchom.sh usun ID → natychmiastowe usunięcie maszyny
# Logowanie: tymczasowe (aws login albo IAM Identity Center: aws configure sso); żadnych stałych kluczy.
set -euo pipefail
R=us-east-1; TYP=g6.8xlarge; LIMIT_GLOWNY=2160   # 36 h ≈ 73 USD za samą maszynę przy 2,0144 USD/h
cd "$(dirname $0)/../.."
case ${1:-} in
  bench) LIMIT=120 ;;
  glowny) LIMIT=$LIMIT_GLOWNY ;;
  usun) aws ec2 terminate-instances --region $R --instance-ids $2; exit ;;
  *) echo "użycie: uruchom.sh bench|glowny|usun ID"; exit 1 ;;
esac
[[ ${POTWIERDZONE:-} == tak ]] || { echo "brak POTWIERDZONE=tak — nic nie uruchamiam"; exit 1; }
AMI=$(aws ssm get-parameter --region $R --name /aws/service/deeplearning/ami/x86_64/oss-nvidia-driver-gpu-pytorch-2.7-ubuntu-22.04/latest/ami-id --query Parameter.Value --output text)
MOJE_IP=$(curl -s https://checkip.amazonaws.com)
aws ec2 describe-key-pairs --region $R --key-names e14 >/dev/null 2>&1 || { aws ec2 create-key-pair --region $R --key-name e14 --query KeyMaterial --output text > ~/.ssh/e14.pem; chmod 600 ~/.ssh/e14.pem; }
SG=$(aws ec2 describe-security-groups --region $R --group-names e14 --query 'SecurityGroups[0].GroupId' --output text 2>/dev/null || true)
if [[ -z $SG || $SG == None ]]; then
  SG=$(aws ec2 create-security-group --region $R --group-name e14 --description "E14: tylko SSH z mojego IP" --query GroupId --output text)
fi
aws ec2 authorize-security-group-ingress --region $R --group-id $SG --protocol tcp --port 22 --cidr $MOJE_IP/32 2>/dev/null || true
sed "s/__LIMIT_MIN__/$LIMIT/" scripts/aws/user_data.sh > /tmp/e14_user_data.sh
aws ec2 run-instances --region $R --instance-type $TYP --image-id $AMI --key-name e14 --security-group-ids $SG \
  --instance-initiated-shutdown-behavior terminate --user-data file:///tmp/e14_user_data.sh \
  --block-device-mappings 'DeviceName=/dev/sda1,Ebs={VolumeSize=100,VolumeType=gp3,DeleteOnTermination=true}' \
  --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=e14-$1}]" --query 'Instances[0].InstanceId' --output text
