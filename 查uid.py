import requests
import sys
from urllib.parse import quote

# 修复Windows控制台编码问题
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def get_endfield_uid():
    # 1. 输入处理
    raw_token = input("请输入 Token (或直接回车读取token.txt): ").strip()

    # 如果为空，尝试从文件读取
    if not raw_token:
        try:
            with open("token.txt", "r", encoding="utf-8") as f:
                lines = f.readlines()
                # 读取长token（以token=开头的行）
                for line in lines:
                    line = line.strip()
                    if line.startswith("token=") and not line.startswith("shortToken="):
                        token = line.split("token=")[-1]
                        print(f"从文件读取token: {token[:20]}...")
                        break
                else:
                    print("token.txt中未找到有效token")
                    return
        except:
            print("未找到token.txt文件")
            return
    else:
        token = raw_token.split("token=")[-1] if "token=" in raw_token else raw_token

    # 2. 构造请求 - 使用quote进行URL编码
    url = f"https://binding-api-account-prod.hypergryph.com/account/binding/v1/binding_list?token={quote(token, safe='')}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Referer': 'https://web-maicong-trial.hypergryph.com/'
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()

        # 3. 解析逻辑 (根据你提供的 JSON 结构)
        # 这里的判断改为 data.get("status")
        if data.get("status") == 0:
            apps = data.get("data", {}).get("list", [])
            found = False
            
            for app in apps:
                if app.get("appName") == "明日方舟：终末地":
                    found = True
                    print(f"\n✅ 找到项目: {app['appName']}")
                    print(f"   是否支持多服: {app['supportMultiServer']}")
                    
                    bindings = app.get("bindingList", [])
                    for i, binding in enumerate(bindings, 1):
                        uid = binding.get("uid")
                        channel = binding.get("channelName", "未知渠道")
                        print(f"   [{i}] UID: {uid} ({channel})")
            
            if not found:
                print("\n❌ 响应成功，但列表中没有“明日方舟：终末地”。")
        else:
            print(f"\n❌ 服务器返回异常: {data.get('msg')} (Status: {data.get('status')})")

    except Exception as e:
        print(f"\n💥 脚本运行出错: {e}")

if __name__ == "__main__":
    get_endfield_uid()