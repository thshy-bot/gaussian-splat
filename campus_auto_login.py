import time
import socket
import requests
import logging
import os
import urllib3

# ================= 配置区域 =================
CONFIG = {
    "BASE_LOGIN_URL": (
         "https://auth.cqcai.edu.cn:802/eportal/portal/login?"
         "callback=dr1044&login_method=1&is_base64encode=1&"
         "user_account=LDAsRzI1MTAzMDA0Mw%3D%3D&"
         "user_password=cXdlcjE0NzI1OC4u&"
         "wlan_user_ip={ip_addr}&"
         "wlan_user_ipv6=&"
         "wlan_user_mac=b082e20d221b&"
         "wlan_ac_ip=192.168.200.1&"
         "wlan_ac_name=NE40E-X16A&"
         "authex_enable=undefined&"
         "jsVersion=4.2.1&"
         "terminal_type=1&"
         "lang=zh-cn&v=9431&lang=zh"
    ),

    "TEST_HOST": "114.114.114.114",
    "TEST_PORT": 53,
    "CHECK_INTERVAL": 60
}

LOG_FILE = "network_monitor.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(message)s",
    encoding="utf-8"
)


def get_local_ip():
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(("8.8.8.8", 80))
        ip = sock.getsockname()[0]
        sock.close()
        return ip
    except Exception as e:
        logging.error(f"获取本地 IP 失败: {e}")
        return None


def check_internet():
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        sock.connect((CONFIG["TEST_HOST"], CONFIG["TEST_PORT"]))
        sock.close()
        return True
    except Exception:
        return False


def login_campus_network():
    current_ip = get_local_ip()

    if not current_ip:
        print("无法获取本机 IP，本次跳过登录。")
        logging.error("无法获取本机 IP，本次跳过登录。")
        return False

    final_url = CONFIG["BASE_LOGIN_URL"].format(ip_addr=current_ip)

    print("====== 脚本开始执行校园网登录函数 ======")
    print(f"本次脚本获取到的 IP：{current_ip}")

    if "wlan_user_mac=" in final_url:
        mac_part = final_url.split("wlan_user_mac=")[1].split("&")[0]
        print(f"本次脚本使用的 MAC：{mac_part}")

    if "user_account=" in final_url:
        account_part = final_url.split("user_account=")[1].split("&")[0]
        print(f"本次脚本使用的账号字段：{account_part}")

    print("脚本即将向校园网认证服务器发送请求...")

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": "https://auth.cqcai.edu.cn:802/"
    }

    try:
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

        response = requests.get(
            final_url,
            headers=headers,
            timeout=10,
            verify=False
        )

        print(f"认证服务器 HTTP 状态码：{response.status_code}")
        print(f"认证服务器返回内容前 300 字符：{response.text[:300]}")

        logging.info(f"认证服务器 HTTP 状态码：{response.status_code}")
        logging.info(f"认证服务器返回内容前 300 字符：{response.text[:300]}")

        if response.status_code == 200:
            print("认证请求已经发送。")
            return True
        else:
            print("认证请求失败。")
            return False

    except Exception as e:
        print(f"发送认证请求时发生错误：{e}")
        logging.error(f"发送认证请求时发生错误：{e}")
        return False


def main():
    print("校园网自动检测脚本已启动")
    print(f"日志文件位置：{os.path.abspath(LOG_FILE)}")

    logging.info("========== 校园网自动检测脚本启动 ==========")

    while True:
        try:
            now = time.strftime("%Y-%m-%d %H:%M:%S")

            if check_internet():
                print(f"[{now}] 网络正常，脚本不执行登录。")
            else:
                print(f"[{now}] 检测到断网，脚本准备执行校园网登录。")
                logging.warning("检测到断网，准备重新认证。")

                login_campus_network()

                time.sleep(5)

                if check_internet():
                    print("脚本登录后，网络已恢复。")
                    logging.info("脚本登录后，网络已恢复。")
                else:
                    print("脚本登录后，仍然无法联网。")
                    logging.error("脚本登录后，仍然无法联网。")

            time.sleep(CONFIG["CHECK_INTERVAL"])

        except KeyboardInterrupt:
            print("脚本已停止。")
            logging.info("脚本被用户手动停止。")
            break

        except Exception as e:
            print(f"程序发生异常：{e}")
            logging.critical(f"程序发生未知异常: {e}")
            time.sleep(10)


if __name__ == "__main__":
    main()