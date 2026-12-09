cmake_minimum_required(VERSION 3.8)
project(desk_arm)

find_package(ament_cmake REQUIRED)

install(DIRECTORY urdf meshes launch rviz config worlds
  DESTINATION share/${PROJECT_NAME})
install(PROGRAMS scripts/demo_motion.py scripts/mimic_joints.py
  DESTINATION lib/${PROJECT_NAME})

ament_package()
