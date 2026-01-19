"""
鹰角网络扫码登录完整实现
支持二维码生成、状态轮询、登录结果获取
"""
import requests
import urllib3
import qrcode
import time
import sys

# 修复Windows控制台编码问题
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class HypergryphLogin:
    """鹰角网络扫码登录类"""
    
    def __init__(self):
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36 Edg/144.0.0.0',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Origin': 'https://user.hypergryph.com',
            'Referer': 'https://user.hypergryph.com/',
            'Sec-Ch-Ua': '"Not(A:Brand";v="8", "Chromium";v="144", "Microsoft Edge";v="144"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"Windows"',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-site'
        }
        self.scan_id = None
        self.scan_url = None
        self.token = None
    
    def generate_qrcode(self):
        """
        生成登录二维码
        
        Returns:
            tuple: (success, scan_id, scan_url, apps)
        """
        print("[1/3] 生成登录二维码...")
        
        url = "https://as.hypergryph.com/general/v1/gen_scan/login"
        
        try:
            res = self.session.post(
                url,
                json={},
                headers=self.headers,
                verify=False
            )
            res.raise_for_status()
            
            data = res.json()
            
            if data.get('status') == 0:
                result = data['data']
                self.scan_id = result['scanId']
                self.scan_url = result['scanUrl']
                apps = result.get('enableScanAppList', [])
                
                print(f"  ✓ 成功生成二维码")
                print(f"  Scan ID: {self.scan_id}")
                print(f"  支持应用: {[app['name'] for app in apps]}")
                
                return True, self.scan_id, self.scan_url, apps
            else:
                print(f"  ✗ API返回错误: {data.get('msg')}")
                return False, None, None, None
                
        except Exception as e:
            print(f"  ✗ 生成二维码失败: {e}")
            return False, None, None, None
    
    def save_qrcode_image(self, url, filename="qrcode.png"):
        """
        将URL生成二维码图片并保存
        
        Args:
            url: 二维码内容URL
            filename: 保存文件名
            
        Returns:
            bool: 是否成功
        """
        print("\n[2/3] 生成二维码图片...")
        
        try:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=2
            )
            qr.add_data(url)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            img.save(filename)
            
            print(f"  ✓ 二维码已保存为: {filename}")
            print(f"  二维码内容: {url}")
            print(f"\n请使用以下任一应用扫描二维码:")
            print("  - 明日方舟")
            print("  - 森空岛")
            print("  - 明日方舟：终末地")
            
            return True
            
        except Exception as e:
            print(f"  ✗ 保存二维码失败: {e}")
            return False
    
    def get_long_token(self, short_token):
        """
        使用短token通过oauth2/grant获取长token

        Args:
            short_token: 从token_by_scan_code获取的短token

        Returns:
            dict or None: 包含长token的字典
        """
        url = "https://as.hypergryph.com/user/oauth2/v2/grant"

        try:
            # 请求体需要包含appCode
            payload = {
                "token": short_token,
                "appCode": "be36d44aa36bfb5b",  # 浏览器使用的appCode
                "type": 1
            }

            res = self.session.post(
                url,
                json=payload,
                headers=self.headers,
                verify=False,
                timeout=10
            )

            if res.status_code == 200:
                data = res.json()
                print(f"  [oauth2_grant] 响应: {data}")

                if data.get('status') == 0:
                    return data.get('data')
                else:
                    print(f"  ✗ 获取长token失败: {data.get('msg')}")
                    return None
            else:
                print(f"  ✗ HTTP错误: {res.status_code}")
                return None

        except Exception as e:
            print(f"  ✗ 获取长token异常: {e}")
            return None

    def get_token_by_scan_code(self, scan_code):
        """
        使用scanCode获取token

        Args:
            scan_code: 扫码后获取的scanCode

        Returns:
            dict or None: 包含token的字典
        """
        url = "https://as.hypergryph.com/user/auth/v1/token_by_scan_code"

        try:
            res = self.session.post(
                url,
                json={"scanCode": scan_code},
                headers=self.headers,
                verify=False,
                timeout=10
            )

            if res.status_code == 200:
                data = res.json()
                print(f"  [token_by_scan_code] 响应: {data}")

                if data.get('status') == 0:
                    return data.get('data')
                else:
                    print(f"  ✗ 获取token失败: {data.get('msg')}")
                    return None
            else:
                print(f"  ✗ HTTP错误: {res.status_code}")
                return None

        except Exception as e:
            print(f"  ✗ 获取token异常: {e}")
            return None

    def poll_login_status(self, timeout=120):
        """
        轮询扫码登录状态

        Args:
            timeout: 超时时间（秒）

        Returns:
            tuple: (success, token, result_data)
        """
        print("\n[3/3] 等待扫码登录...")
        print("提示: 请在手机上扫描二维码并确认登录")

        if not self.scan_id:
            print("  ✗ 未找到scan_id，请先生成二维码")
            return False, None, None

        # 使用正确的GET请求端点
        url = f"https://as.hypergryph.com/general/v1/scan_status?scanId={self.scan_id}"

        start_time = time.time()
        error_count = 0
        last_scan_code = None

        while time.time() - start_time < timeout:
            try:
                res = self.session.get(
                    url,
                    headers=self.headers,
                    verify=False,
                    timeout=10
                )

                if res.status_code == 200:
                    data = res.json()

                    status = data.get('status')
                    msg = data.get('msg', '')
                    data_content = data.get('data', {})

                    # 检查scanCode是否变化
                    current_scan_code = data_content.get('scanCode')
                    if current_scan_code and current_scan_code != last_scan_code:
                        print(f"\n  [调试] scanCode已更新!")
                        last_scan_code = current_scan_code

                    # 状态映射（根据HAR文件分析）
                    status_map = {
                        100: "未扫码",
                        101: "已扫码，等待确认",
                        0: "已确认，获取scanCode"  # 返回scanCode
                    }

                    status_text = status_map.get(status, f"未知状态({status})")

                    if status == 101:
                        # 已扫码，继续等待
                        print(f"\r  [{int(time.time() - start_time):03d}s] {status_text}...", end='', flush=True)

                    elif status == 0:
                        # 获取到scanCode，需要调用token_by_scan_code
                        scan_code = data_content.get('scanCode')
                        if scan_code:
                            print(f"\n  ✓ 获取到scanCode，正在获取token...")

                            # 调用token_by_scan_code获取短token
                            short_token_result = self.get_token_by_scan_code(scan_code)

                            if short_token_result:
                                short_token = short_token_result['token']
                                print(f"  ✓ 获取短token: {short_token}")

                                # 使用短token调用oauth2/grant获取长token
                                long_token_result = self.get_long_token(short_token)

                                if long_token_result:
                                    long_token = long_token_result['token']
                                    print(f"  ✓ 获取长token: {long_token[:20]}...")
                                    # 保存短token到结果中
                                    long_token_result['shortToken'] = short_token
                                    return True, long_token, long_token_result
                                else:
                                    return False, None, long_token_result
                            else:
                                return False, None, short_token_result

                    status_text = status_map.get(status, f"未知状态({status})")

                    if status == 2:
                        print(f"\n  ✓ {status_text}")

                        # 提取token
                        self.token = data_content.get('token')

                        if self.token:
                            print(f"  Token: {self.token}")
                            return True, self.token, data_content
                        else:
                            print(f"  ✗ 未获取到token")
                            return False, None, data_content

                    elif status in [3, 4]:
                        print(f"\n  ✗ {status_text}")
                        return False, None, data_content

                    else:
                        # 继续轮询
                        print(f"\r  [{int(time.time() - start_time):03d}s] {status_text}...", end='', flush=True)
                        error_count = 0  # 重置错误计数

                else:
                    print(f"\n  ✗ HTTP错误: {res.status_code}")

                time.sleep(2)

            except Exception as e:
                error_count += 1
                print(f"\n  ✗ 检查状态出错: {e}")

                if error_count >= 3:
                    print(f"\n  连续出错{error_count}次")

                time.sleep(2)

        print(f"\n  ✗ 超时 ({timeout}秒)，未完成登录")
        return False, None, None
    
    def run(self, timeout=120):
        """
        运行完整的扫码登录流程
        
        Args:
            timeout: 轮询超时时间（秒）
            
        Returns:
            tuple: (success, token, apps)
        """
        print("=" * 60)
        print("鹰角网络扫码登录")
        print("=" * 60)
        
        try:
            # 1. 生成二维码
            success, scan_id, scan_url, apps = self.generate_qrcode()
            
            if not success:
                return False, None, None
            
            # 2. 保存二维码图片
            self.save_qrcode_image(scan_url)
            
            # 3. 轮询登录状态
            success, token, result = self.poll_login_status(timeout)
            
            print("\n" + "=" * 60)
            
            if success:
                print("登录成功！")
                print("=" * 60)
                print(f"Token: {token}")
                print("\n提示: 您可以使用此token访问其他鹰角网络API")

                # 自动保存短token和长token到文件
                with open("token.txt", "w", encoding="utf-8") as f:
                    f.write(f"token={token}\n")
                    if result and 'shortToken' in result:
                        f.write(f"shortToken={result['shortToken']}\n")
                print(f"\nToken已自动保存到: token.txt")

                return True, token, apps
            else:
                print("登录失败")
                print("=" * 60)
                return False, None, None
                
        except KeyboardInterrupt:
            print("\n\n用户中断程序")
            return False, None, None
        except Exception as e:
            print(f"\n程序异常: {e}")
            import traceback
            traceback.print_exc()
            return False, None, None


def main():
    """主函数"""
    # 检查依赖
    try:
        import qrcode
    except ImportError:
        print("错误: 缺少依赖库")
        print("请运行: pip install qrcode[pil] requests")
        return
    
    # 创建登录实例并运行
    login = HypergryphLogin()
    success, token, apps = login.run(timeout=120)
    
    if success:
        print(f"\n✓ 登录成功！")
        print(f"  Token: {token}")
        print(f"  可用应用: {[app['name'] for app in apps]}")
    else:
        print("\n✗ 登录失败或已取消")


if __name__ == "__main__":
    main()
