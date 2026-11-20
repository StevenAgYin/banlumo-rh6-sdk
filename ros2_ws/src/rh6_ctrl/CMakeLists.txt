cmake_minimum_required(VERSION 3.5)
project(rh6_ctrl)

# Default to C99
if(NOT CMAKE_C_STANDARD)
  set(CMAKE_C_STANDARD 99)
endif()

# Default to C++17
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  # add_compile_options(-Wall -Wextra -Wpedantic)
  add_compile_options(-Wno-unused-variable -Wno-cpp )
  # add_compile_options(-Wno-cpp)
endif()


include_directories(include)
include_directories(lib)


# 根据系统架构选择正确的库文件
if(CMAKE_SYSTEM_PROCESSOR MATCHES "aarch64|arm64|ARM64")
    # ARM 64位架构
    set(LIB_NAME "RyhandArm64")
    message(STATUS "Detected ARM64 architecture, using libRyhandArm64.so")
elseif(CMAKE_SYSTEM_PROCESSOR MATCHES "x86_64|AMD64")
    # x86_64架构
    set(LIB_NAME "Ryhand64")
    message(STATUS "Detected x86_64 architecture, using libRyhand64.so")
else()
    # 默认尝试ARM版本（适用于大多数嵌入式系统）
    set(LIB_NAME "RyhandArm64")
    message(WARNING "Unknown architecture ${CMAKE_SYSTEM_PROCESSOR}, defaulting to libRyhandArm64.so")
endif()

find_library(RUIYAN_SRC_LIB
    NAMES ${LIB_NAME}
    PATHS ${CMAKE_CURRENT_SOURCE_DIR}/lib
    NO_DEFAULT_PATH  # 禁止在其他路径中搜索
)

# 根据架构确定库路径
if(CMAKE_SYSTEM_PROCESSOR MATCHES "aarch64|arm64|ARM64")
    set(LIB_SEARCH_PATHS /usr/lib/aarch64-linux-gnu /usr/lib)
else()
    set(LIB_SEARCH_PATHS /usr/lib/x86_64-linux-gnu /usr/lib)
endif()

# 查找URDF相关系统库
find_library(URDFDOM_MODEL_LIB
  NAMES urdfdom_model
  PATHS ${LIB_SEARCH_PATHS}
  NO_DEFAULT_PATH
)

find_library(URDFDOM_SENSOR_LIB
  NAMES urdfdom_sensor
  PATHS ${LIB_SEARCH_PATHS}
  NO_DEFAULT_PATH
)

find_library(URDFDOM_WORLD_LIB
  NAMES urdfdom_world
  PATHS ${LIB_SEARCH_PATHS}
  NO_DEFAULT_PATH
)

# 检查URDF库是否找到（可选，不强制要求）
if (URDFDOM_MODEL_LIB)
  message(STATUS "URDF model library found: ${URDFDOM_MODEL_LIB}")
else()
  message(WARNING "URDF model library not found, some features may not work")
endif()

# 确保库文件被找到
if (NOT RUIYAN_SRC_LIB)
    message(FATAL_ERROR 
        "Library not found!\n"
        "  Expected library: lib${LIB_NAME}.so\n"
        "  Search path: ${CMAKE_CURRENT_SOURCE_DIR}/lib\n"
        "  Architecture: ${CMAKE_SYSTEM_PROCESSOR}\n"
        "  Available libraries in lib/:\n"
        "    - libRyhand64.so (x86_64)\n"
        "    - libRyhandArm64.so (ARM64/aarch64)\n"
        "  Please ensure the correct library file exists for your architecture."
    )
endif()

# 验证库文件架构兼容性
if(EXISTS ${RUIYAN_SRC_LIB})
    message(STATUS "Library found: ${RUIYAN_SRC_LIB}")
    # 尝试使用 file 命令检查库文件架构（如果可用）
    execute_process(
        COMMAND file ${RUIYAN_SRC_LIB}
        OUTPUT_VARIABLE LIB_FILE_INFO
        ERROR_QUIET
    )
    if(LIB_FILE_INFO)
        message(STATUS "Library file info: ${LIB_FILE_INFO}")
    endif()
else()
    message(FATAL_ERROR "Library file does not exist: ${RUIYAN_SRC_LIB}")
endif()


include_directories(include)



# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)

find_package(rh6_cmd REQUIRED)
find_package(rh6_msg REQUIRED)

find_package(ament_index_cpp REQUIRED)
find_package(Eigen3 REQUIRED)
find_package(eigen3_cmake_module REQUIRED)

# 查找pinocchio包
find_package(pinocchio REQUIRED)
message(STATUS "Using ROS2 pinocchio package")



add_executable(rh_ctrl src/ryhandlib_port.c src/can_socket.c src/rh6_ctrl.cpp )
target_include_directories(rh_ctrl PUBLIC include lib )
target_link_libraries(rh_ctrl 
  ${RUIYAN_SRC_LIB}
  rclcpp::rclcpp
  pinocchio::pinocchio
  ament_index_cpp::ament_index_cpp
)
ament_target_dependencies(rh_ctrl rclcpp rh6_cmd rh6_msg pinocchio ament_index_cpp geometry_msgs Eigen3 eigen3_cmake_module)


add_executable(rh_test
  src/rh6_test.cpp
  src/ryhandlib_port.c
  src/can_socket.c
)
target_include_directories(rh_test PUBLIC include lib)
target_link_libraries(rh_test
  ${RUIYAN_SRC_LIB}
)
ament_target_dependencies(rh_test rclcpp rh6_cmd)



add_executable(rh6_kinematics src/rh6_kinematics.cpp)
target_link_libraries(rh6_kinematics
  rclcpp::rclcpp
  pinocchio::pinocchio
  ament_index_cpp::ament_index_cpp
  ${URDFDOM_MODEL_LIB}
  ${URDFDOM_SENSOR_LIB}
  ${URDFDOM_WORLD_LIB}
)
ament_target_dependencies(rh6_kinematics sensor_msgs rclcpp pinocchio ament_index_cpp geometry_msgs Eigen3 eigen3_cmake_module)




install(TARGETS
  rh_ctrl rh_test rh6_kinematics
  DESTINATION lib/${PROJECT_NAME}
)


install(FILES ${RUIYAN_SRC_LIB}
  DESTINATION lib/
)

install(DIRECTORY launch/
  DESTINATION share/${PROJECT_NAME}/launch
  FILES_MATCHING PATTERN "*.launch.py")

install(DIRECTORY config/
  DESTINATION share/${PROJECT_NAME}/config
  FILES_MATCHING PATTERN "*.yaml")

install(DIRECTORY urdf
  DESTINATION share/${PROJECT_NAME}
)

# Install meshes to both locations for compatibility
install(DIRECTORY urdf/meshes/
  DESTINATION share/${PROJECT_NAME}/urdf/meshes
  FILES_MATCHING PATTERN "*.STL"
)

# Also install to share/${PROJECT_NAME}/meshes/ for package://rh6_ctrl/meshes/ URLs
install(DIRECTORY urdf/meshes/
  DESTINATION share/${PROJECT_NAME}/meshes
  FILES_MATCHING PATTERN "*.STL"
)

install(DIRECTORY rviz/
  DESTINATION share/${PROJECT_NAME}/rviz
  FILES_MATCHING PATTERN "*.rviz")




if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # uncomment the line when a copyright and license is not present in all source files
  #set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # uncomment the line when this package is not in a git repo
  #set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()


