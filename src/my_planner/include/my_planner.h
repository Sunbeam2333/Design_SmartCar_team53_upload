#ifndef MY_PLANNER_H
#define MY_PLANNER_H
#include <ros/ros.h>
#include <nav_core/base_local_planner.h>
#include <tf2_ros/buffer.h>
#include <costmap_2d/costmap_2d_ros.h>
#include <geometry_msgs/PoseStamped.h>
#include <geometry_msgs/Twist.h>
#include <tf/transform_listener.h>
namespace my_planner {
    class MyPlanner : public nav_core::BaseLocalPlanner {
    public:
        // 构造函数和析构函数声明
        MyPlanner();
        ~MyPlanner() override;

        // 重写基类方法
        void initialize(std::string name, tf2_ros::Buffer* tf, costmap_2d::Costmap2DROS* costmap_ros) override;
        bool setPlan(const std::vector<geometry_msgs::PoseStamped>& plan) override;
        bool computeVelocityCommands(geometry_msgs::Twist& cmd_vel) override;
        bool isGoalReached() override;
    private:
        int plan_size;
        bool first_target_selected_;
        

    };
}  // namespace my_planner

#endif  // MY_PLANNER_H
