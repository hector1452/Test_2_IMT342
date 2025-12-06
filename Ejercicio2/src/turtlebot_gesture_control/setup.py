from setuptools import setup

package_name = 'turtlebot_gesture_control'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='rocko',
    maintainer_email='ivan.campos@ucb.edu.bo',
    description='Control del TurtleBot3 mediante gestos corporales',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
    'console_scripts': [
        'gesture_detector = turtlebot_gesture_control.gesture_detector:main',
        'gesture_cmd_vel = turtlebot_gesture_control.gesture_cmd_vel:main',
    ],
},
)

