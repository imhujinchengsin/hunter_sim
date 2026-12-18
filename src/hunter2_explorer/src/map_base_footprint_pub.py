#!/usr/bin/env python
import rospy
import tf
from nav_msgs.msg import Odometry

def handle_odom_msg(msg):
    br = tf.TransformBroadcaster()
    br.sendTransform((msg.pose.pose.position.x, msg.pose.pose.position.y, msg.pose.pose.position.z),
                     (msg.pose.pose.orientation.x, msg.pose.pose.orientation.y,
                      msg.pose.pose.orientation.z, msg.pose.pose.orientation.w),
                      msg.header.stamp,
                     "base_footprint",
                     "map")

def listener():
    rospy.init_node('base_footprint_to_map_tf_broadcaster')

    rospy.Subscriber('/ackermann_steering_controller/odom', Odometry, handle_odom_msg)

    rospy.spin()

if __name__ == '__main__':
    listener()