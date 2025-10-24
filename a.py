#!/usr/bin/env python3
import rospy
import actionlib
import time
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from geometry_msgs.msg import Quaternion, Point

class WaypointNavigator:
    def __init__(self):
        # 初始化节点
        rospy.init_node('waypoint_navigator', anonymous=True)
        
        # 创建move_base的客户端
        self.client = actionlib.SimpleActionClient('move_base', MoveBaseAction)
        rospy.loginfo("等待move_base服务器连接...")
        self.client.wait_for_server()
        rospy.loginfo("已连接到move_base服务器")
        
        # 预设A1对应的导航点 (x, y, 四元数姿态)
        # 四元数设置了z和w分量，代表绕z轴的旋转
        self.waypoints_A1 = [
            (1.0, 0.0, Quaternion(0.0, 0.0, 0.0, 1.0)),   # 点1
            (2.0, 0.0, Quaternion(0.0, 0.0, 0.0, 1.0)), # 点2 (约45度)
            (3.0, 0.0, Quaternion(0.0, 0.0, 0.0, 1.0)),   # 点3 (90度)
            (4.0, 0.0, Quaternion(0.0, 0.0, 0.0, 1.0)) # 点4 (约-45度)
        ]
        
        # 预设A2对应的导航点 (x, y, 四元数姿态)
        self.waypoints_A2 = [
            (-1.0, 0.0, Quaternion(0.0, 0.0, 1.0, 0.0)),  # 点1 (90度)
            (-2.0, -1.0, Quaternion(0.0, 0.0, 0.707, 0.707)), # 点2 (约45度)
            (-3.0, -1.0, Quaternion(0.0, 0.0, 0.0, 1.0)),  # 点3 (0度)
            (-3.0, -2.0, Quaternion(0.0, 0.0, -0.707, 0.707)) # 点4 (约-45度)
        ]
        
        rospy.loginfo("导航点控制器已初始化")
        rospy.loginfo("请输入 'A1' 或 'A2' 开始对应的导航，然后输入要暂停的点位序号")

    def send_goal(self, x, y, quaternion):
        """发送单个导航目标点"""
        goal = MoveBaseGoal()
        goal.target_pose.header.frame_id = "map"  # 使用地图坐标系
        goal.target_pose.header.stamp = rospy.Time.now()
        
        # 设置位置
        goal.target_pose.pose.position = Point(x, y, 0.0)
        
        # 设置姿态
        goal.target_pose.pose.orientation = quaternion
        
        # 发送目标
        self.client.send_goal(goal)
        rospy.loginfo("已发送导航目标: (%.2f, %.2f)" % (x, y))
        
        # 等待结果
        wait = self.client.wait_for_result()
        if not wait:
            rospy.logerr("动作服务器连接丢失")
            return False
        else:
            return self.client.get_result()

    def navigate_waypoints(self, waypoints, sequence_name, pause_at):
        """执行指定的导航点序列，在指定位置暂停"""
        rospy.loginfo(f"开始执行{sequence_name}导航点序列，将在第%d个点暂停10秒" % pause_at)
        
        for i, (x, y, quat) in enumerate(waypoints, 1):
            rospy.loginfo("前往第%d个导航点..." % i)
            
            # 发送导航目标并等待到达
            result = self.send_goal(x, y, quat)
            
            if not result:
                rospy.logerr("无法到达第%d个导航点，停止导航" % i)
                return
            
            rospy.loginfo("已到达第%d个导航点" % i)
            
            # 检查是否需要暂停
            if i == pause_at:
                rospy.loginfo("在第%d个导航点暂停10秒..." % i)
                time.sleep(10)
                rospy.loginfo("暂停结束，继续导航")
        
        rospy.loginfo(f"{sequence_name}所有导航点已完成!")

    def run(self):
        """主循环，处理用户输入"""
        while not rospy.is_shutdown():
            # 获取用户输入
            user_input = input("请输入指令 (A1/A2) 或 'q' 退出: ").strip()
            
            if user_input.lower() == 'q':
                rospy.loginfo("程序退出")
                break
                
            if user_input == 'A1':
                # 获取暂停位置
                try:
                    pause_input = input(f"请输入要暂停的点位序号 (1-{len(self.waypoints_A1)}): ")
                    pause_at = int(pause_input)
                    
                    if 1 <= pause_at <= len(self.waypoints_A1):
                        self.navigate_waypoints(self.waypoints_A1, "A1", pause_at)
                    else:
                        rospy.logwarn(f"无效的序号，请输入1到{len(self.waypoints_A1)}之间的数字")
                        
                except ValueError:
                    rospy.logwarn("无效输入，请输入数字")
                    
            elif user_input == 'A2':
                # 获取暂停位置
                try:
                    pause_input = input(f"请输入要暂停的点位序号 (1-{len(self.waypoints_A2)}): ")
                    pause_at = int(pause_input)
                    
                    if 1 <= pause_at <= len(self.waypoints_A2):
                        self.navigate_waypoints(self.waypoints_A2, "A2", pause_at)
                    else:
                        rospy.logwarn(f"无效的序号，请输入1到{len(self.waypoints_A2)}之间的数字")
                        
                except ValueError:
                    rospy.logwarn("无效输入，请输入数字")
                    
            else:
                rospy.logwarn("未知指令，请输入 'A1'、'A2' 或 'q'")

if __name__ == '__main__':
    try:
        navigator = WaypointNavigator()
        navigator.run()
    except rospy.ROSInterruptException:
        rospy.loginfo("程序被中断")
    except Exception as e:
        rospy.logerr("发生错误: %s" % str(e))
