#!/bin/bash

# AWS Lightsail Instance Creation Script
# Requires AWS CLI to be configured with appropriate credentials

set -e

INSTANCE_NAME="fusion-saas-backend"
BLUEPRINT_ID="ubuntu_22_04"
BUNDLE_ID="nano_2_0"  # 1GB RAM, 1 vCPU, 40GB SSD - $5/month
REGION="us-east-1"

echo "🚀 Creating AWS Lightsail instance..."

# Create instance
aws lightsail create-instances \
    --instance-names $INSTANCE_NAME \
    --availability-zone ${REGION}a \
    --blueprint-id $BLUEPRINT_ID \
    --bundle-id $BUNDLE_ID \
    --region $REGION

echo "⏳ Waiting for instance to be running..."
sleep 30

# Get instance details
INSTANCE_INFO=$(aws lightsail get-instance \
    --instance-name $INSTANCE_NAME \
    --region $REGION)

PUBLIC_IP=$(echo $INSTANCE_INFO | jq -r '.instance.publicIpAddress')
PRIVATE_IP=$(echo $INSTANCE_INFO | jq -r '.instance.privateIpAddress')

echo "✅ Instance created!"
echo "📋 Instance Details:"
echo "   Name: $INSTANCE_NAME"
echo "   Public IP: $PUBLIC_IP"
echo "   Private IP: $PRIVATE_IP"
echo ""
echo "🔗 Connect with:"
echo "   ssh ubuntu@$PUBLIC_IP"
echo ""
echo "📝 Next steps:"
echo "   1. SSH into the instance"
echo "   2. Run the deployment script"
echo "   3. Create static IP and attach to instance"

