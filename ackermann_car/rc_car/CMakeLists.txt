cmake_minimum_required(VERSION 3.8)
project(rc_car)

find_package(ament_cmake REQUIRED)

install(DIRECTORY urdf meshes launch rviz config worlds
  DESTINATION share/${PROJECT_NAME})
install(PROGRAMS scripts/demo_motion.py
  DESTINATION lib/${PROJECT_NAME})

ament_package()
