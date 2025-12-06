from setuptools import setup
import os
from glob import glob

package_name = 'dqn_bot'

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
    maintainer='hector_alain',
    maintainer_email='tu_email@ejemplo.com',
    description='DQN Navigation Robot',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'train_node = dqn_bot.train_node:main',
            'test_node = dqn_bot.test_node:main',
        ],
    },
)
