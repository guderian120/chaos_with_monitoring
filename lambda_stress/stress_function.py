import boto3
import random
import time
import logging
import os

# Initialize AWS Clients
eks_client = boto3.client('eks')
ec2_client = boto3.client('ec2')
cloudwatch = boto3.client('logs')

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    # Get the EKS cluster name from environment variables
    cluster_name = os.getenv('EKS_CLUSTER_NAME', 'cluster-name')
    
    try:
        # Step 1: List all nodegroups in the EKS cluster
        nodegroups = eks_client.list_nodegroups(clusterName=cluster_name)['nodegroups']
        logger.info(f"Found Nodegroups: {nodegroups}")
        
        # Step 2: Get instances in the random nodegroup
        nodegroup = random.choice(nodegroups)
        logger.info(f"Selected Nodegroup: {nodegroup}")
        
        # Get the instances in the nodegroup (Scaling Group)
        instances = eks_client.describe_nodegroup(clusterName=cluster_name, nodegroupName=nodegroup)['nodegroup']['instances']
        instance_ids = [instance['instanceId'] for instance in instances]
        
        # Step 3: Terminate random instance from the list
        instance_to_terminate = random.choice(instance_ids)
        logger.info(f"Terminating instance: {instance_to_terminate}")
        
        ec2_client.terminate_instances(InstanceIds=[instance_to_terminate])
        
        # Step 4: Simulate network problems in the VPC
        # stress_network()
        
        # Log termination action
        logger.info(f"Successfully terminated instance {instance_to_terminate} in nodegroup {nodegroup}.")
    
    except Exception as e:
        logger.error(f"Error: {str(e)}")

def stress_network():
    try:
        # Simulate VPC issues: Randomly modify route table or security group rules
        vpc_id = os.getenv('VPC_ID', 'vpc-id')
        route_tables = ec2_client.describe_route_tables(Filters=[{'Name': 'vpc-id', 'Values': [vpc_id]}])['RouteTables']
        random_route_table = random.choice(route_tables)
        route_id = random.choice(random_route_table['Routes'])['RouteId']
        
        # Delete a route
        logger.info(f"Deleting route: {route_id}")
        ec2_client.delete_route(RouteTableId=random_route_table['RouteTableId'], DestinationCidrBlock='0.0.0.0/0')

        # Modify Security Group rules to simulate issues
        security_groups = ec2_client.describe_security_groups(Filters=[{'Name': 'vpc-id', 'Values': [vpc_id]}])['SecurityGroups']
        random_sg = random.choice(security_groups)
        
        # Revoke inbound rule
        logger.info(f"Revoking inbound rule for security group: {random_sg['GroupId']}")
        ec2_client.revoke_security_group_ingress(GroupId=random_sg['GroupId'], IpPermissions=[{
            'IpProtocol': 'tcp',
            'FromPort': 80,
            'ToPort': 80,
            'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
        }])
        
        # Simulate network overload by creating a high number of traffic requests
        simulate_network_overload()

    except Exception as e:
        logger.error(f"Error simulating VPC issues: {str(e)}")

def simulate_network_overload():
    try:
        # Generate extensive traffic or simulate network latency (e.g., ping tests)
        logger.info("Simulating network overload by generating excessive traffic...")
        for i in range(100):
            # network attack goes here
            time.sleep(0.1)
        
    except Exception as e:
        logger.error(f"Error simulating network overload: {str(e)}")
