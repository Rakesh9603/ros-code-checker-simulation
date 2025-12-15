import rospy

def main():
    rospy.init_node('bad_node')
    while True:
        print("Running forever")

main()
