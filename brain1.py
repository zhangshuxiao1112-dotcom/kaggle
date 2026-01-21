import requests
import json
from os.path import expanduser
from requests.auth import HTTPBasicAuth

# 加载凭据文件
with open(expanduser('brain_credentials.txt')) as f:
    credentials = json.load(f)

# 从列表中提取用户名和密码
username, password = credentials

# 创建会话对象
sess = requests.Session()

# 设置基本身份验证
sess.auth = HTTPBasicAuth(username, password)

# 向API发送POST请求进行身份验证
response = sess.post('https://api.worldquantbrain.com/authentication')

# 打印响应状态和内容以调试
print(response.status_code)
print(response.json())

simulation_data = {
    'type': 'REGULAR',
    'settings': {
        'instrumentType': 'EQUITY',#股票类型
        'region': 'USA',#美国市场
        'universe': 'TOP3000',#前三千支股票（效率较高）
        'delay': 1,#延迟一天，用今天的数据预测明天的数据
        'decay': 0,#衰减参数
        'neutralization': 'INDUSTRY',#行业中性化
        'truncation': 0.08,#截断参数，限制股票购买集中度风险
        'pasteurization': 'ON',#数据清洗是否开启
        'unitHandling': 'VERIFY',#单位一致性
        'nanHandling': 'OFF',#NaN值处理关闭
        'language': 'FASTEXPR',#快速表达式语言
        'visualization': False,#关闭可视化应用
    },
    'regular': 'liabilities/assets'  ##alpha表达式 资产负债比率
}

from time import sleep
#这个配置定义了一个量化因子仿真的所有参数，测试的是负债资产比

sim_resp = sess.post(
    'https://api.worldquantbrain.com/simulations',
    json=simulation_data,
)
#获取仿真进度URL
sim_progress_url = sim_resp.headers['Location']
#轮询仿真进度直到完成
while True:
    sim_progress_resp = sess.get(sim_progress_url)
    retry_after_sec = float(sim_progress_resp.headers.get("Retry-After", 0))
    if retry_after_sec == 0:  # simulation done!模拟仿真完成!
        break
    sleep(retry_after_sec)

alpha_id = sim_progress_resp.json()["alpha"]  # the final simulation result 模拟最终模拟结果

print(alpha_id)
# %%

# %%

# %%

# %%

# %%

# %%

