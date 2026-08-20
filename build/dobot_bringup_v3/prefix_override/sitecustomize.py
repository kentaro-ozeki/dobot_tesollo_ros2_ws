import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/tech_ozeki/dobot_tesollo_ros2_ws/install/dobot_bringup_v3'
