# 通用工具函数

import math


def calculate_distance(point1, point2):
    """
    计算两点之间的距离
    :param point1: 第一个点 (x, y)
    :param point2: 第二个点 (x, y)
    :return: 两点之间的距离
    """
    return math.sqrt((point1[0] - point2[0]) ** 2 + (point1[1] - point2[1]) ** 2)
