from flask import Flask, render_template, request, jsonify
import json
import random
from datetime import datetime

app = Flask(__name__)

# 身体部位映射
body_part_mapping = {
    "腰": "腰部",
    "腰部": "腰部",
    "腰椎": "腰部",
    "膝": "膝盖",
    "膝盖": "膝盖",
    "膝关节": "膝盖",
    "肩": "肩膀",
    "肩膀": "肩膀",
    "肩关节": "肩膀",
    "颈": "颈部",
    "颈部": "颈部",
    "颈椎": "颈部",
    "肘": "手肘",
    "手肘": "手肘",
    "肘关节": "手肘",
    "腕": "手腕",
    "手腕": "手腕",
    "腕关节": "手腕",
    "踝": "脚踝",
    "脚踝": "脚踝",
    "踝关节": "脚踝",
    "髋": "髋关节",
    "髋关节": "髋关节",
    "腿": "腿部",
    "腿部": "腿部",
    "臂": "手臂",
    "手臂": "手臂"
}

# 症状映射
symptom_mapping = {
    "痛": "疼痛",
    "疼痛": "疼痛",
    "疼": "疼痛",
    "痛疼": "疼痛",
    "僵硬": "僵硬",
    "僵": "僵硬",
    "肿": "肿胀",
    "肿胀": "肿胀",
    "肿涨": "肿胀",
    "麻": "麻木",
    "麻木": "麻木",
    "酸": "酸痛",
    "酸痛": "酸痛",
    "酸麻": "酸痛",
    "无力": "无力",
    "乏力": "无力"
}

# 康复知识数据库
rehab_database = {
    "腰部": {
        "疼痛": {
            "轻度": [
                {"name": "腰部伸展", "description": "仰卧，膝盖弯曲，双脚平放在地上，慢慢将膝盖向胸部拉", "sets": 3, "reps": 10, "duration": "15秒/次"},
                {"name": "猫牛式", "description": "四肢着地，吸气时抬头塌腰，呼气时低头弓背", "sets": 3, "reps": 10, "duration": "5秒/次"}
            ],
            "中度": [
                {"name": "桥式", "description": "仰卧，膝盖弯曲，双脚平放在地上，抬起臀部直到身体成一条直线", "sets": 3, "reps": 12, "duration": "10秒/次"},
                {"name": "侧腰拉伸", "description": "站立，一手叉腰，另一手向上伸展，向对侧倾斜", "sets": 2, "reps": 8, "duration": "20秒/次"}
            ],
            "重度": [
                {"name": "骨盆倾斜", "description": "仰卧，膝盖弯曲，双脚平放在地上，收紧腹部，将下背部压向地面", "sets": 3, "reps": 15, "duration": "5秒/次"},
                {"name": "小燕飞", "description": "俯卧，手臂放在身体两侧，同时抬起头部、胸部和腿部", "sets": 2, "reps": 8, "duration": "5秒/次"}
            ]
        },
        "僵硬": {
            "轻度": [
                {"name": "腰部旋转", "description": "仰卧，膝盖弯曲，双脚平放在地上，慢慢将膝盖向一侧转动", "sets": 2, "reps": 10, "duration": "10秒/次"},
                {"name": "站立前屈", "description": "站立，双脚与肩同宽，慢慢向前弯腰，双手尽量触地", "sets": 2, "reps": 5, "duration": "15秒/次"}
            ],
            "中度": [
                {"name": "腰部伸展", "description": "俯卧，用手肘支撑上身，慢慢抬起胸部", "sets": 3, "reps": 8, "duration": "10秒/次"},
                {"name": "坐姿扭转", "description": "坐在椅子上，双脚平放在地上，慢慢向一侧扭转身体", "sets": 2, "reps": 8, "duration": "10秒/次"}
            ],
            "重度": [
                {"name": "婴儿式", "description": "跪坐，臀部坐在脚跟上，身体向前弯曲，手臂向前伸展", "sets": 3, "reps": 5, "duration": "20秒/次"},
                {"name": "腰部按摩", "description": "用手指轻轻按摩腰部肌肉，缓解僵硬", "sets": 1, "reps": 1, "duration": "5分钟"}
            ]
        },
        "肿胀": {
            "轻度": [
                {"name": "冰敷", "description": "用冰袋敷在腰部肿胀部位，每次15分钟", "sets": 2, "reps": 1, "duration": "15分钟/次"},
                {"name": "腰部抬高", "description": "仰卧，腰部下方垫一个枕头，抬高腰部", "sets": 1, "reps": 1, "duration": "30分钟/次"}
            ],
            "中度": [
                {"name": "加压包扎", "description": "用弹性绷带轻轻包扎腰部肿胀部位", "sets": 1, "reps": 1, "duration": "数小时/次"},
                {"name": "轻度活动", "description": "进行轻度的腰部活动，促进血液循环", "sets": 2, "reps": 10, "duration": "5分钟/次"}
            ],
            "重度": [
                {"name": "休息", "description": "避免剧烈运动，充分休息", "sets": 1, "reps": 1, "duration": "数天"},
                {"name": "就医", "description": "建议及时就医，进行专业治疗", "sets": 1, "reps": 1, "duration": "立即"}
            ]
        }
    },
    "膝盖": {
        "疼痛": {
            "轻度": [
                {"name": "靠墙静蹲", "description": "背靠墙，双脚与肩同宽，慢慢弯曲膝盖，保持姿势", "sets": 3, "reps": 10, "duration": "10秒/次"},
                {"name": "直腿抬高", "description": "仰卧，一条腿弯曲，另一条腿伸直抬起", "sets": 3, "reps": 12, "duration": "5秒/次"}
            ],
            "中度": [
                {"name": "股四头肌收缩", "description": "坐在椅子上，膝盖伸直，用力收缩股四头肌", "sets": 3, "reps": 15, "duration": "5秒/次"},
                {"name": "半蹲", "description": "双脚与肩同宽，慢慢弯曲膝盖到45度，保持姿势", "sets": 3, "reps": 10, "duration": "10秒/次"}
            ],
            "重度": [
                {"name": "膝盖伸展", "description": "坐在椅子上，慢慢伸直膝盖，保持姿势", "sets": 3, "reps": 10, "duration": "10秒/次"},
                {"name": "脚踝泵", "description": "坐在椅子上，双脚上下移动脚踝", "sets": 3, "reps": 20, "duration": "1秒/次"}
            ]
        },
        "僵硬": {
            "轻度": [
                {"name": "膝盖弯曲伸展", "description": "坐在椅子上，慢慢弯曲和伸直膝盖", "sets": 3, "reps": 15, "duration": "2秒/次"},
                {"name": "小腿拉伸", "description": "站立，一只脚在前，另一只脚在后，慢慢向前倾斜", "sets": 2, "reps": 8, "duration": "15秒/次"}
            ],
            "中度": [
                {"name": "股四头肌拉伸", "description": "站立，一只脚向后弯曲，用手抓住脚踝", "sets": 2, "reps": 8, "duration": "15秒/次"},
                {"name": "腘绳肌拉伸", "description": "坐在地上，一条腿伸直，另一条腿弯曲，身体向前倾斜", "sets": 2, "reps": 8, "duration": "15秒/次"}
            ],
            "重度": [
                {"name": "膝盖按摩", "description": "用手指轻轻按摩膝盖周围的肌肉", "sets": 1, "reps": 1, "duration": "5分钟"},
                {"name": "热敷", "description": "用热毛巾敷在膝盖上，缓解僵硬", "sets": 1, "reps": 1, "duration": "15分钟"}
            ]
        },
        "肿胀": {
            "轻度": [
                {"name": "冰敷", "description": "用冰袋敷在膝盖肿胀部位，每次15分钟", "sets": 2, "reps": 1, "duration": "15分钟/次"},
                {"name": "抬高腿部", "description": "仰卧，将腿部抬高至心脏以上，促进血液回流", "sets": 1, "reps": 1, "duration": "30分钟/次"}
            ],
            "中度": [
                {"name": "加压包扎", "description": "用弹性绷带轻轻包扎膝盖肿胀部位", "sets": 1, "reps": 1, "duration": "数小时/次"},
                {"name": "轻度活动", "description": "进行轻度的膝盖活动，促进血液循环", "sets": 2, "reps": 10, "duration": "5分钟/次"}
            ],
            "重度": [
                {"name": "休息", "description": "避免剧烈运动，充分休息", "sets": 1, "reps": 1, "duration": "数天"},
                {"name": "就医", "description": "建议及时就医，进行专业治疗", "sets": 1, "reps": 1, "duration": "立即"}
            ]
        }
    },
    "肩膀": {
        "疼痛": {
            "轻度": [
                {"name": "钟摆运动", "description": "弯腰，手臂自然下垂，做顺时针和逆时针的圆周运动", "sets": 2, "reps": 10, "duration": "1圈/次"},
                {"name": "肩部伸展", "description": "一只手臂横过胸部，用另一只手轻轻拉动", "sets": 2, "reps": 8, "duration": "15秒/次"}
            ],
            "中度": [
                {"name": "手臂画圈", "description": "站立，手臂伸直，做顺时针和逆时针的圆周运动", "sets": 2, "reps": 10, "duration": "1圈/次"},
                {"name": "肩部外旋", "description": "侧躺，手臂弯曲90度，慢慢向外旋转手臂", "sets": 3, "reps": 10, "duration": "2秒/次"}
            ],
            "重度": [
                {"name": "肩部内旋", "description": "侧躺，手臂弯曲90度，慢慢向内旋转手臂", "sets": 3, "reps": 10, "duration": "2秒/次"},
                {"name": "肩部放松", "description": "坐姿，放松肩部，慢慢上下移动肩膀", "sets": 3, "reps": 15, "duration": "1秒/次"}
            ]
        },
        "僵硬": {
            "轻度": [
                {"name": "耸肩", "description": "站立，慢慢抬起肩膀，然后放下", "sets": 3, "reps": 15, "duration": "1秒/次"},
                {"name": "手臂交叉", "description": "站立，手臂在背后交叉，慢慢向上抬起", "sets": 2, "reps": 8, "duration": "10秒/次"}
            ],
            "中度": [
                {"name": "肩部伸展", "description": "站立，一只手臂向上伸展，然后向对侧倾斜", "sets": 2, "reps": 8, "duration": "15秒/次"},
                {"name": "肩部旋转", "description": "站立，手臂伸直，做大圆圈运动", "sets": 2, "reps": 10, "duration": "1圈/次"}
            ],
            "重度": [
                {"name": "肩部按摩", "description": "用手指轻轻按摩肩部肌肉", "sets": 1, "reps": 1, "duration": "5分钟"},
                {"name": "热敷", "description": "用热毛巾敷在肩部，缓解僵硬", "sets": 1, "reps": 1, "duration": "15分钟"}
            ]
        },
        "肿胀": {
            "轻度": [
                {"name": "冰敷", "description": "用冰袋敷在肩部肿胀部位，每次15分钟", "sets": 2, "reps": 1, "duration": "15分钟/次"},
                {"name": "肩部抬高", "description": "保持肩部抬高，促进血液回流", "sets": 1, "reps": 1, "duration": "数小时/次"}
            ],
            "中度": [
                {"name": "加压包扎", "description": "用弹性绷带轻轻包扎肩部肿胀部位", "sets": 1, "reps": 1, "duration": "数小时/次"},
                {"name": "轻度活动", "description": "进行轻度的肩部活动，促进血液循环", "sets": 2, "reps": 10, "duration": "5分钟/次"}
            ],
            "重度": [
                {"name": "休息", "description": "避免剧烈运动，充分休息", "sets": 1, "reps": 1, "duration": "数天"},
                {"name": "就医", "description": "建议及时就医，进行专业治疗", "sets": 1, "reps": 1, "duration": "立即"}
            ]
        }
    },
    "颈部": {
        "疼痛": {
            "轻度": [
                {"name": "颈部伸展", "description": "缓慢向左右两侧倾斜头部，每个方向保持10秒", "sets": 2, "reps": 5, "duration": "10秒/次"},
                {"name": "颈部旋转", "description": "缓慢向左右两侧旋转头部，每个方向保持10秒", "sets": 2, "reps": 5, "duration": "10秒/次"}
            ],
            "中度": [
                {"name": "颈部按压", "description": "用手指轻轻按压颈部肌肉，缓解疼痛", "sets": 1, "reps": 1, "duration": "5分钟/次"},
                {"name": "颈部支撑", "description": "使用颈部支撑枕，保持颈部自然曲度", "sets": 1, "reps": 1, "duration": "数小时/次"}
            ],
            "重度": [
                {"name": "休息", "description": "避免长时间保持同一姿势，充分休息", "sets": 1, "reps": 1, "duration": "数天"},
                {"name": "热敷", "description": "用热毛巾敷在颈部，缓解疼痛", "sets": 1, "reps": 1, "duration": "15分钟/次"}
            ]
        },
        "僵硬": {
            "轻度": [
                {"name": "颈部拉伸", "description": "缓慢低头和抬头，每个动作保持10秒", "sets": 2, "reps": 5, "duration": "10秒/次"},
                {"name": "肩部放松", "description": "放松肩部，慢慢上下移动肩膀", "sets": 3, "reps": 15, "duration": "1秒/次"}
            ],
            "中度": [
                {"name": "颈部按摩", "description": "用手指轻轻按摩颈部肌肉，缓解僵硬", "sets": 1, "reps": 1, "duration": "5分钟/次"},
                {"name": "热敷", "description": "用热毛巾敷在颈部，缓解僵硬", "sets": 1, "reps": 1, "duration": "15分钟/次"}
            ],
            "重度": [
                {"name": "专业治疗", "description": "建议寻求专业物理治疗师的帮助", "sets": 1, "reps": 1, "duration": "立即"},
                {"name": "姿势调整", "description": "调整工作和生活姿势，避免颈部过度劳累", "sets": 1, "reps": 1, "duration": "长期"}
            ]
        }
    },
    "手肘": {
        "疼痛": {
            "轻度": [
                {"name": "手肘伸展", "description": "缓慢伸直和弯曲手肘，每个动作保持5秒", "sets": 3, "reps": 10, "duration": "5秒/次"},
                {"name": "握力练习", "description": "使用握力球进行轻度握力练习", "sets": 3, "reps": 10, "duration": "2秒/次"}
            ],
            "中度": [
                {"name": "手腕伸展", "description": "缓慢向上和向下伸展手腕，每个动作保持10秒", "sets": 2, "reps": 5, "duration": "10秒/次"},
                {"name": "冰敷", "description": "用冰袋敷在手肘疼痛部位，每次15分钟", "sets": 2, "reps": 1, "duration": "15分钟/次"}
            ],
            "重度": [
                {"name": "休息", "description": "避免使用手肘进行重复性动作，充分休息", "sets": 1, "reps": 1, "duration": "数天"},
                {"name": "就医", "description": "建议及时就医，进行专业治疗", "sets": 1, "reps": 1, "duration": "立即"}
            ]
        },
        "僵硬": {
            "轻度": [
                {"name": "手肘弯曲伸展", "description": "缓慢弯曲和伸直手肘，每个动作保持5秒", "sets": 3, "reps": 15, "duration": "5秒/次"},
                {"name": "手腕旋转", "description": "缓慢旋转手腕，顺时针和逆时针各10次", "sets": 2, "reps": 10, "duration": "1圈/次"}
            ],
            "中度": [
                {"name": "手肘按摩", "description": "用手指轻轻按摩手肘周围的肌肉", "sets": 1, "reps": 1, "duration": "5分钟/次"},
                {"name": "热敷", "description": "用热毛巾敷在手肘上，缓解僵硬", "sets": 1, "reps": 1, "duration": "15分钟/次"}
            ],
            "重度": [
                {"name": "专业治疗", "description": "建议寻求专业物理治疗师的帮助", "sets": 1, "reps": 1, "duration": "立即"},
                {"name": "姿势调整", "description": "调整工作和生活姿势，避免手肘过度劳累", "sets": 1, "reps": 1, "duration": "长期"}
            ]
        }
    }
}

# 识别身体部位
def identify_body_part(user_input):
    for key, value in body_part_mapping.items():
        if key in user_input:
            return value
    return user_input

# 识别症状
def identify_symptom(user_input):
    for key, value in symptom_mapping.items():
        if key in user_input:
            return value
    return user_input

# 模拟AI分析函数
def analyze_symptoms(body_part, symptom, description):
    # 识别身体部位和症状
    identified_body_part = identify_body_part(body_part)
    identified_symptom = identify_symptom(symptom)
    
    # 简单的症状严重程度分析
    severity = "轻度"
    if "严重" in description or "剧烈" in description:
        severity = "重度"
    elif "明显" in description or "持续" in description:
        severity = "中度"
    
    return identified_body_part, identified_symptom, severity

# 生成康复方案
def generate_rehab_plan(body_part, symptom, severity, age, gender, exercise_habits):
    # 识别身体部位和症状
    identified_body_part = identify_body_part(body_part)
    identified_symptom = identify_symptom(symptom)
    
    if identified_body_part in rehab_database and identified_symptom in rehab_database[identified_body_part]:
        exercises = rehab_database[identified_body_part][identified_symptom].get(severity, [])
        # 根据用户信息调整方案
        if age > 60:
            # 老年人适当减少强度
            for exercise in exercises:
                exercise['reps'] = max(5, exercise['reps'] - 3)
                exercise['duration'] = exercise['duration'].replace('15秒', '10秒').replace('20秒', '15秒')
        if exercise_habits == "经常运动":
            # 经常运动的人适当增加强度
            for exercise in exercises:
                exercise['reps'] += 2
        return identified_body_part, identified_symptom, exercises
    return body_part, symptom, []

# 分析用户反馈
def analyze_feedback(feedback):
    # 简单的情感分析
    positive_words = ["缓解", "改善", "好转", "有效", "舒服"]
    negative_words = ["加重", "恶化", "疼痛", "不适", "无效"]
    
    positive_count = sum(1 for word in positive_words if word in feedback)
    negative_count = sum(1 for word in negative_words if word in feedback)
    
    if positive_count > negative_count:
        return "改善"
    elif negative_count > positive_count:
        return "恶化"
    else:
        return "稳定"

# 调整康复方案
def adjust_rehab_plan(feedback_result, current_plan):
    adjusted_plan = current_plan.copy()
    if feedback_result == "改善":
        # 适当增加强度
        for exercise in adjusted_plan:
            exercise['reps'] += 2
            if exercise['sets'] < 4:
                exercise['sets'] += 1
    elif feedback_result == "恶化":
        # 减少强度
        for exercise in adjusted_plan:
            exercise['reps'] = max(5, exercise['reps'] - 2)
            exercise['sets'] = max(2, exercise['sets'] - 1)
    return adjusted_plan

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/result')
def result():
    return render_template('result.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    body_part = data.get('body_part')
    symptom = data.get('symptom')
    description = data.get('description')
    age = data.get('age', 30)
    gender = data.get('gender', '男')
    exercise_habits = data.get('exercise_habits', '偶尔运动')
    
    # 分析症状严重程度
    identified_body_part, identified_symptom, severity = analyze_symptoms(body_part, symptom, description)
    
    # 生成康复方案
    final_body_part, final_symptom, rehab_plan = generate_rehab_plan(body_part, symptom, severity, age, gender, exercise_habits)
    
    return jsonify({
        'severity': severity,
        'body_part': final_body_part,
        'symptom': final_symptom,
        'rehab_plan': rehab_plan
    })

@app.route('/feedback', methods=['POST'])
def feedback():
    data = request.json
    feedback_text = data.get('feedback')
    current_plan = data.get('current_plan', [])
    
    # 分析反馈
    feedback_result = analyze_feedback(feedback_text)
    
    # 调整康复方案
    adjusted_plan = adjust_rehab_plan(feedback_result, current_plan)
    
    return jsonify({
        'feedback_result': feedback_result,
        'adjusted_plan': adjusted_plan
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)