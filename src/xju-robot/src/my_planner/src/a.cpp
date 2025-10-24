#include <ros/ros.h>
#include <nav_msgs/Path.h>
#include <geometry_msgs/PoseStamped.h>
#include <iostream>
#include <vector>
#include <iomanip>

// 打印使用说明
void printUsage() {
    std::cout << "\n===== 自定义路径点输入工具 =====" << std::endl;
    std::cout << "  操作说明:" << std::endl;
    std::cout << "  1. 输入 'a' 新增路径点" << std::endl;
    std::cout << "  2. 输入 'p' 发布当前路径" << std::endl;
    std::cout << "  3. 输入 'c' 清空当前路径" << std::endl;
    std::cout << "  4. 输入 'l' 查看当前路径" << std::endl;
    std::cout << "  5. 输入 'q' 退出程序" << std::endl;
    std::cout << "================================\n" << std::endl;
}

int main(int argc, char**argv) {
    ros::init(argc, argv, "custom_path_publisher");
    ros::NodeHandle nh;
    
    // 创建路径发布器
    ros::Publisher path_pub = nh.advertise<nav_msgs::Path>("/my_custom_path", 1);
    std::vector<geometry_msgs::PoseStamped> waypoints;  // 存储路径点
    std::string frame_id = "map";  // 路径坐标系，可根据需要修改
    
    printUsage();
    char input;
    bool running = true;
    
    while (running && ros::ok()) {
        std::cout << "请输入指令: ";
        std::cin >> input;
        
        switch (input) {
            case 'a': {
                // 添加新路径点
                double x, y;
                std::cout << "请输入路径点 x 坐标: ";
                std::cin >> x;
                std::cout << "请输入路径点 y 坐标: ";
                std::cin >> y;
                
                // 创建路径点
                geometry_msgs::PoseStamped pose;
                pose.header.frame_id = frame_id;
                pose.pose.position.x = x;
                pose.pose.position.y = y;
                pose.pose.position.z = 0.0;  // 假设在平面上运动
                pose.pose.orientation.w = 1.0;  // 默认姿态（无旋转）
                
                waypoints.push_back(pose);
                std::cout << "已添加路径点 " << waypoints.size()-1 
                          << ": (" << x << ", " << y << ")\n" << std::endl;
                break;
            }
            
            case 'p': {
                // 发布路径
                if (waypoints.empty()) {
                    std::cout << "路径为空，请先添加路径点!\n" << std::endl;
                    break;
                }
                
                nav_msgs::Path path;
                path.header.frame_id = frame_id;
                path.header.stamp = ros::Time::now();
                path.poses = waypoints;  // 将存储的路径点添加到路径中
                
                path_pub.publish(path);
                std::cout << "已发布路径，包含 " << waypoints.size() << " 个路径点\n" << std::endl;
                break;
            }
            
            case 'c': {
                // 清空路径
                waypoints.clear();
                std::cout << "已清空所有路径点\n" << std::endl;
                break;
            }
            
            case 'l': {
                // 查看当前路径
                if (waypoints.empty()) {
                    std::cout << "当前路径为空\n" << std::endl;
                    break;
                }
                
                std::cout << "\n===== 当前路径点列表 =====" << std::endl;
                std::cout << std::setw(5) << "索引" 
                          << std::setw(10) << "x坐标" 
                          << std::setw(10) << "y坐标" << std::endl;
                std::cout << "-------------------------" << std::endl;
                
                for (size_t i = 0; i < waypoints.size(); ++i) {
                    std::cout << std::setw(5) << i 
                              << std::setw(10) << std::fixed << std::setprecision(2) 
                              << waypoints[i].pose.position.x 
                              << std::setw(10) << std::fixed << std::setprecision(2) 
                              << waypoints[i].pose.position.y << std::endl;
                }
                std::cout << "=========================\n" << std::endl;
                break;
            }
            
            case 'q': {
                // 退出程序
                running = false;
                std::cout << "程序退出\n" << std::endl;
                break;
            }
            
            default:
                std::cout << "无效指令，请重新输入!\n" << std::endl;
                printUsage();
                break;
        }
        
        ros::spinOnce();
    }
    
    return 0;
}