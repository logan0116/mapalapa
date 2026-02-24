# 我的第一个Multiagent项目

系统包含5个独立的Agent服务，通过HTTP API进行通信。

## 流程图

```mermaid
sequenceDiagram
    participant U as User
    participant P as Planer
    participant L as Leader
    participant W1 as Worker1(特征识别)
    participant W2 as Worker2(工步划分)
    participant W3 as Worker3(工艺参数推荐)
    participant W4 as Worker4(G代码生成)
    participant R as Reviewer
    participant C as Recorder

    U->>L: 一般任务
    P->>L: 定时/手动触发任务
    L->>C: 获取历史长期记忆
    C-->>L: 返回记忆
    L->>W1: 分发任务（特征识别）
    W1-->>L: 返回执行结果
    L->>R: 提交结果评审
    R-->>L: 返回评审结果
    L-->>U: 结果确认
    U->>L: 用户确认
    L->>W2: 分发任务（工步划分）
    W2-->>L: 返回执行结果
    L->>R: 提交结果评审
    R-->>L: 返回评审结果
    L-->>U: 结果确认
    U->>L: 用户确认
    L->>W3: 分发任务（工艺参数推荐）
    W3-->>L: 返回执行结果
    L->>R: 提交结果评审
    R-->>L: 返回评审结果
    L-->>U: 结果确认
    U->>L: 用户确认
    L->>W4: 分发任务（G代码生成）
    W4-->>L: 返回执行结果
    L->>R: 提交结果评审
    R-->>L: 返回评审结果
    L-->>U: 结果确认
    U->>L: 用户确认
    L->>C: 记录任务信息
    C-->>L: 返回记录结果
    L-->>U: 返回最终结果
```


## 1. Planer (定时规划器)

### 功能
- 在`lifespan`启动时创建定时任务
- 每分钟发送当前时间信息给Leader
- 根据用户配置的时间规则触发任务

### 技术栈
- FastAPI + LangGraph
- APScheduler (定时任务)

### 配置 (config/schedule.yaml)
```yaml
schedules:
  - name: morning_task
    cron: "0 8 * * *"  # 每天早上8点
    task: morning_report
    message: "生成早间报告"
  
  - name: night_task
    cron: "0 22 * * *"  # 每天晚上10点
    task: night_summary
    message: "生成晚间总结"
```

---

## 2. Leader (任务分发器)

### 功能
- 接收来自Planer或User的任务
- 根据任务类型分发到合适的Worker
- 协调Worker、Reviewer、Recorder

### 技术栈
- FastAPI + LangGraph

### Worker路由配置 (config/workers.yaml)
```yaml
workers:
  - name: worker_data
    description: 数据处理Worker
    tasks:
      - data_analysis
      - data_fetch
      - data_clean
  
  - name: worker_report
    description: 报告生成Worker
    tasks:
      - generate_report
      - format_report
      - send_report
  
  - name: worker_notification
    description: 通知Worker
    tasks:
      - send_email
      - send_sms
      - send_webhook
```

---

## 3. Worker (任务执行器)

### 功能
- 执行具体任务
- 返回执行结果

### 技术栈
- FastAPI + LangGraph

---

## 4. Reviewer (结果评审)

### 功能
- 评审Worker的执行结果
- 判断结果是否合格
- 决定是否需要重试

### 技术栈
- FastAPI + LangGraph

---

## 5. Recorder (记录存储)

### 功能
- 记录任务执行信息到数据库
- 提供查询接口

### 技术栈
- FastAPI + SQLAlchemy

---

## 数据库设计

### 表: task_records

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| task | String | 任务名称 |
| worker | String | 执行Worker |
| status | String | 执行状态 |
| result | Text | 执行结果 |
| created_at | DateTime | 创建时间 |
| updated_at | DateTime | 更新时间 |

---

## Docker 配置

### docker-compose.yaml
```yaml
version: '3.8'

services:
  planer:
    build: ./planer
    ports:
      - "8001:8001"
    volumes:
      - ./config:/app/config
    environment:
      - SERVICE_NAME=planer
      - LEADER_URL=http://leader:8002

  leader:
    build: ./leader
    ports:
      - "8002:8002"
    volumes:
      - ./config:/app/config
    environment:
      - SERVICE_NAME=leader

  worker:
    build: ./worker
    ports:
      - "8003:8003"
    volumes:
      - ./config:/app/config
    environment:
      - SERVICE_NAME=worker

  reviewer:
    build: ./reviewer
    ports:
      - "8004:8004"
    volumes:
      - ./config:/app/config
    environment:
      - SERVICE_NAME=reviewer

  recorder:
    build: ./recorder
    ports:
      - "8005:8005"
    volumes:
      - ./data:/app/data
    environment:
      - SERVICE_NAME=recorder
      - DATABASE_URL=sqlite:///./data/records.db

  nginx:
    image: nginx:latest
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - planer
      - leader
      - worker
      - reviewer
      - recorder
```

---

## 项目结构

```
mapalapa/
├── config/
│   ├── schedule.yaml      # Planer定时配置
│   ├── workers.yaml       # Worker路由配置
│   └── database.yaml      # 数据库配置
├── planer/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py        # FastAPI入口
│   │   ├── scheduler.py   # 定时任务
│   │   └── agent.py       # LangGraph Agent
│   ├── requirements.txt
│   └── Dockerfile
├── leader/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── router.py     # 任务分发逻辑
│   │   └── agent.py
│   ├── requirements.txt
│   └── Dockerfile
├── worker/
│   ├── app/
│   ├── requirements.txt
│   └── Dockerfile
├── reviewer/
│   ├── app/
│   ├── requirements.txt
│   └── Dockerfile
├── recorder/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── models.py     # SQLAlchemy模型
│   │   └── database.py
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yaml
└── README.md
```

---

## 注意事项

1. 五个Agent运行在五个独立的Docker容器中
2. Agent间通过HTTP API通信
3. 配置通过config目录统一管理
4. 使用docker-compose统一启动和编排
5. Recorder使用SQLite作为默认数据库（可切换MySQL/PostgreSQL）
