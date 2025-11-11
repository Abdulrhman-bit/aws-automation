import boto3
import time
import requests

REGION = "eu-west-1"                # المنطقةبتاعتي
AMI_ID = "ami-049442a6cf8319180"    # Ubuntu في eu-west-1
INSTANCE_TYPE = "t3.small"
KEY_NAME = "first-project"          
SECURITY_GROUP_ID = "sg-013154eda26e1090f"
TAG_NAME = "automated-webserver"

USER_DATA = """#!/bin/bash
apt update -y
apt install -y apache2
echo "<h1>Hello from Automated EC2 Server</h1><p>Deployed by Python Script</p>" > /var/www/html/index.html
systemctl enable apache2
systemctl start apache2
"""


def main():
    ec2 = boto3.resource('ec2', region_name=REGION)

    print("Launching EC2 instance...")
    instances = ec2.create_instances(
        ImageId=AMI_ID,
        MinCount=1,
        MaxCount=1,
        InstanceType=INSTANCE_TYPE,
        KeyName=KEY_NAME,
        SecurityGroupIds=[SECURITY_GROUP_ID],
        UserData=USER_DATA,
        TagSpecifications=[{
            'ResourceType': 'instance',
            'Tags': [{'Key': 'Name', 'Value': TAG_NAME}]
        }]
    )

    inst = instances[0]
    inst.wait_until_running()
    inst.reload()

    public_ip = inst.public_ip_address
    print(f"Instance launched! Public IP: {public_ip}")

    # انتظر Apache يشتغل
    print("Waiting 45 seconds for Apache to start...")
    time.sleep(45)

    # تحقق من الصفحة
    try:
        r = requests.get(f"http://{public_ip}")
        if r.status_code == 200:
            print("✅ Web server is up and running!")
            print(f"Open in browser: http://{public_ip}")
        else:
            print(f"⚠️ Web server returned status: {r.status_code}")
    except Exception as e:
        print("❌ Could not reach the server:", e)


if __name__ == "__main__":
    main()
