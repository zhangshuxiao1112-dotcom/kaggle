import requests
import json
import time
import pandas as pd
import numpy as np
from os.path import expanduser
from requests.auth import HTTPBasicAuth




def sign_in():
    # Load credentials # 加载凭证
    with open(expanduser('brain_credentials.txt')) as f:
        credentials = json.load(f)

    # Extract username and password from the list # 从列表中提取用户名和密码
    username, password = credentials

    # Create a session object # 创建会话对象
    sess = requests.Session()

    # Set up basic authentication # 设置基本身份验证
    sess.auth = HTTPBasicAuth(username, password)

    # Send a POST request to the API for authentication # 向API发送POST请求进行身份验证
    response = sess.post('https://api.worldquantbrain.com/authentication')

    # Print response status and content for debugging # 打印响应状态和内容以调试
    print(response.status_code)
    print(response.json())
    return sess


sess = sign_in()



# 获取数据集ID为fundamental6（Company Fundamental Data for Equity）下的所有数据字段
### Get Data_fields like Data Explorer 获取所有满足条件的数据字段及其ID
def get_datafields(
        s,
        searchScope,
        dataset_id: str = '',
        search: str = '',
        request_delay: float = 1.0,
        max_retries: int = 3,
        random_seed: int = None
):
    """
    获取满足条件的数据字段，带有速率限制处理和随机排序
    
    参数:
        s: 认证的会话对象
        searchScope: 搜索范围字典
        dataset_id: 数据集 ID
        search: 搜索关键词
        request_delay: 请求间隔（秒）
        max_retries: 最大重试次数
        random_seed: 随机种子 (默认: None，不排序)
                    设置一个整数可以得到可复现的随机排序
                    不同的种子会产生不同的排序结果
    
    返回:
        pd.DataFrame: 包含数据字段信息的 DataFrame
    """
    
    instrument_type = searchScope['instrumentType']
    region = searchScope['region']
    delay = searchScope['delay']
    universe = searchScope['universe']

    if len(search) == 0:
        url_template = "https://api.worldquantbrain.com/data-fields?" + \
                       f"instrumentType={instrument_type}" + \
                       f"&region={region}&delay={str(delay)}&universe={universe}&dataset.id={dataset_id}&limit=50" + \
                       "&offset={x}"
        count = s.get(url_template.format(x=0)).json()['count']
    else:
        url_template = "https://api.worldquantbrain.com/data-fields?" + \
                       f"instrumentType={instrument_type}" + \
                       f"&region={region}&delay={str(delay)}&universe={universe}&limit=50" + \
                       f"&search={search}" + \
                       "&offset={x}"
        count = 100

    datafields_list = []
    print(f"开始分页获取数据 (每页 50 条，总计 {count} 条)...\n")
    
    for x in range(0, count, 50):
        page_num = x // 50 + 1
        retries = 0
        success = False
        
        while retries <= max_retries and not success:
            try:
                # 请求前延迟
                if x > 0:
                    time.sleep(request_delay)
                
                response = s.get(url_template.format(x=x))
                response.raise_for_status()
                
                data = response.json()
                if 'results' in data and data['results']:
                    datafields_list.append(data['results'])
                    print(f"✓ 第 {page_num} 页 (offset={x})")
                
                success = True
                    
            except Exception as e:
                retries += 1
                error_msg = str(e)
                
                if "429" in error_msg:
                    if retries <= max_retries:
                        wait_time = request_delay * (2 ** (retries - 1))
                        print(f"⚠ 第 {page_num} 页遇到速率限制，等待 {wait_time:.1f} 秒后重试 (第 {retries} 次)...")
                        time.sleep(wait_time)
                    else:
                        print(f"✗ 第 {page_num} 页失败 (重试 {max_retries} 次后放弃)")
                        success = True
                else:
                    print(f"✗ 第 {page_num} 页失败: {error_msg}")
                    success = True

    datafields_list_flat = [item for sublist in datafields_list for item in sublist]

    datafields_df = pd.DataFrame(datafields_list_flat)
    
    # ========== 添加随机排序功能 ==========
    if random_seed is not None:
        np.random.seed(random_seed)
        # 随机排序 DataFrame
        datafields_df = datafields_df.sample(frac=1).reset_index(drop=True)
        print(f"\n✓ 已应用随机种子 {random_seed} 进行排序\n")
    
    return datafields_df


# ========== 使用示例 ==========

# 爬取id
searchScope = {'region': 'USA', 'delay': 1, 'universe': 'TOP3000', 'instrumentType': 'EQUITY'}

# ===== 方案 A: 不进行随机排序（保持原始顺序）=====
# fundamental6 = get_datafields(s=sess, searchScope=searchScope, dataset_id='fundamental6', request_delay=1.5, max_retries=3)

# ===== 方案 B: 使用随机种子进行排序 =====
# 每个人设置不同的随机种子，就会得到不同的排序
MY_RANDOM_SEED = 42  # 注意不要修改这个数字，每个人用不同的数字（例如: 42, 123, 999 等）

fundamental6 = get_datafields(
    s=sess, 
    searchScope=searchScope, 
    dataset_id='fundamental6', 
    request_delay=1.5, 
    max_retries=3,
    random_seed=MY_RANDOM_SEED  # 添加随机种子参数
)

# 筛选（这里是type的MATRIX）
fundamental6 = fundamental6[fundamental6['type'] == "MATRIX"]
fundamental6.head()

datafields_list_fundamental6 = fundamental6['id'].values
print(datafields_list_fundamental6)
print(len(datafields_list_fundamental6))


#6. 修改的模版运行可获得更多可提交的alpha，比如把cap换比如把cap换成
# cap/assets / liabilities / revenue / sales / debt / ebit / ebitda / equity / intpn / capex之类的数据字段变化模版，还可以尝试在表达式前面加负号变化模版寻找更多的Alpha。


# 将datafield替换到Alpha模板(框架)中group_rank({fundamental model data}/cap,subindustry)批量生成Alpha
alpha_list = []
#批量生成alpha，模版应用配置封装
for index,datafield in enumerate(datafields_list_fundamental6,start=82):
    alpha_expression = f'group_rank(({datafield})/cap, subindustry)'
    print(f"正在循环第 {index} 个元素,组装alpha表达式: {alpha_expression}")
    simulation_data = {
        "type": "REGULAR",
        "settings": {
            "instrumentType": "EQUITY",
            "region": "USA",
            "universe": "TOP3000",
            "delay": 1,
            "decay": 0,#alpha信号随时间衰减的速度，衰减公式：权重=exp（-decacy✖️days），适合短期策略，快速适应市场变化，可能错过长期趋势
            "neutralization": "INDUSTRY",#消除行业偏差，公式：中性化alpha=原alpha-子行业平均alpha，得到更纯净的alpha变化
            "truncation": 0.08,#限制极端alpha值，将极端alpha值限制在0.08之内，防止过度集中投资和黑天鹅风险
            "pasteurization": "ON",
            "unitHandling": "VERIFY",
            "nanHandling": "ON",
            "language": "FASTEXPR",
            "visualization": False,
        },
        "regular": alpha_expression
    }
    alpha_list.append(simulation_data)

print(f"there are {len(alpha_list)} Alphas to simulate")
print(alpha_list[0])


# 将Alpha一个一个发送至服务器进行回测,并检查是否断线，如断线则重连，并继续发送
#循环提交：每一百个重新断点续连，否则会被踢出来
from time import sleep

for index,alpha in enumerate(alpha_list,start=1):
    if index < 0:   #如果中断重跑，可以修改1从指定位置重跑，即可跳过已经模拟过的Alpha
        continue
    if index % 100 == 0:
        sess = sign_in()
        print(f"重新登录，当前index为{index}")
        
    sim_resp = sess.post(
        'https://api.worldquantbrain.com/simulations',
        json=alpha,
    )

    try:
        sim_progress_url = sim_resp.headers['Location']
        while True:
            sim_progress_resp = sess.get(sim_progress_url)
            retry_after_sec = float(sim_progress_resp.headers.get("Retry-After", 0))
            if retry_after_sec == 0:  # simulation done!模拟完成!
                break
            sleep(retry_after_sec)
        alpha_id = sim_progress_resp.json()["alpha"]  # the final simulation result.# 最终模拟结果
        print(f"{index}: {alpha_id}: {alpha['regular']}")
    except:
        print("no location, sleep for 10 seconds and try next alpha.“没有位置，睡10秒然后尝试下一个字母。”")
        sleep(10)
        
