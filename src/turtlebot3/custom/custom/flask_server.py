import rclpy
from rclpy.node import Node
from action_msgs.msg import GoalStatusArray
from geometry_msgs.msg import PoseStamped
from flask import Flask, request, jsonify
import threading


POINTS = [
    {
        'name': 'A',
        'header.frame_id': 'map',
        'pos.x': 1.0,
        'pos.y': 0.0,
        'pos.z': 0.0,
        'oren.x': 0.0,
        'oren.y': 0.0,
        'oren.z': 0.0,
        'oren.w': 1.0,
    },
]


class ROSNode(Node):
    def __init__(self):
        super().__init__("flask_ros_node")
        self.publisher = self.create_publisher(PoseStamped, "goal_pose", 10)
        self.subscription = self.create_subscription(
            GoalStatusArray,
            "navigate_to_pose/_action/status",
            self.listener_callback,
            10,
        )
        self.latest_data = "No data yet"

    def listener_callback(self, msg):
        self.latest_data = msg

    def publish_command(self, cmd):
        msg = PoseStamped()
        msg.header.frame_id = cmd['header.frame_id']
        msg.header.stamp = self.get_clock().now().to_msg()

        msg.pose.position.x = cmd['pos.x']
        msg.pose.position.y = cmd['pos.y']
        msg.pose.position.z = cmd['pos.z']
        msg.pose.orientation.x = cmd['oren.x']
        msg.pose.orientation.y = cmd['oren.y']
        msg.pose.orientation.z = cmd['oren.x']
        msg.pose.orientation.w = cmd['oren.w']

        self.publisher.publish(msg)


app = Flask(__name__)
ros_node = None


@app.route("/send_goal", methods=['POST'])
def home():
    data = request.json.pose
    ros_node.publish_command(data)
    return 'OK', 200

@app.route('/get_status', methods=['GET'])
def get_status():
    return jsonify(ros_node.latest_data)
    

def run_flask():
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)


def main():
    global ros_node
    rclpy.init()
    ros_node = ROSNode()

    flask_thread = threading.Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()

    try:
        rclpy.spin(ros_node)
    except KeyboardInterrupt:
        pass
    finally:
        ros_node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
