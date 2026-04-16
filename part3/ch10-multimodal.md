# 第10章 多模态Agent

> 本章目标：理解多模态大模型的基础架构，掌握视觉、图像生成、语音、视频等多种模态的Agent开发能力

## 10.1 多模态大模型基础

### 10.1.1 VLM架构

**视觉语言模型（Vision-Language Model）**是将视觉信息与语言模型结合的架构：

```
┌──────────────────────────────────────────────────────┐
│              多模态大模型架构                          │
├──────────────────────────────────────────────────────┤
│                                                      │
│   图像 ──→ 视觉Encoder ──→ 视觉嵌入 ──┐              │
│                                              │        │
│   文本 ──→ 语言Embedding ───────────────┤→ 融合    │
│                                              │        │
│   融合表示 ──→ LLM Decoder ──→ 输出文本            │
│                                                      │
└──────────────────────────────────────────────────────┘
```

### 10.1.2 主流多模态模型对比

| 模型 | 视觉理解 | 图像生成 | 上下文 | 特点 |
|------|----------|----------|--------|------|
| **GPT-4V** | ★★★★★ | ☆ | 128K | 能力强，价格高 |
| **Claude 3.5** | ★★★★☆ | ☆ | 200K | 推理能力强 |
| **Gemini 1.5** | ★★★★★ | ★★★★☆ | 1M | 视频理解 |
| **LLaVA** | ★★★★☆ | ☆ | 4K | 开源可本地部署 |
| **Qwen-VL** | ★★★★☆ | ☆ | 8K | 中文优化 |

### 10.1.3 多模态Prompt技巧

```python
# 多模态Prompt设计
multimodal_prompt = """
请分析这张图片中的场景：

[图片]

请描述：
1. 图片中有什么？
2. 场景的主要元素
3. 图片传达的情感或信息
"""
```

## 10.2 视觉理解Agent

### 10.2.1 图像理解

```python
from openai import OpenAI

client = OpenAI()

# GPT-4V图像理解
response = client.chat.completions.create(
    model="gpt-4-vision-preview",
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "描述这张图片"},
                {"type": "image_url", "image_url": {"url": "https://example.com/image.jpg"}}
            ]
        }
    ],
    max_tokens=300
)

print(response.choices[0].message.content)
```

### 10.2.2 文档理解

```python
class DocumentUnderstandingAgent:
    """文档理解Agent"""
    
    def __init__(self, llm):
        self.llm = llm
    
    def analyze_document(self, image_path):
        """分析文档"""
        
        # 读取图片
        import base64
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode()
        
        prompt = """
        请分析这张文档图片：
        1. 文档类型（名片、发票、合同等）
        2. 提取关键信息
        3. 如果是表格，请提取表格结构
        """
        
        response = self.llm.chat.completions.create(
            model="gpt-4-vision-preview",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}}
                ]
            }]
        )
        
        return response.choices[0].message.content
```

### 10.2.3 OCR增强

```python
import easyocr

class OCRAgent:
    """OCR Agent - 结合EasyOCR和多模态理解"""
    
    def __init__(self, llm):
        self.ocr = easyocr.Reader(['en', 'ch_sim'])
        self.llm = llm
    
    def extract_and_understand(self, image_path):
        """OCR提取+理解"""
        
        # Step 1: OCR提取文字
        results = self.ocr.readtext(image_path)
        extracted_text = "\n".join([text for _, text, _ in results])
        
        # Step 2: LLM理解
        prompt = f"""
        以下是从图片中OCR提取的文字，可能有错误：
        
        {extracted_text}
        
        请：
        1. 纠正可能的OCR错误
        2. 整理成结构化格式
        3. 提取关键信息
        """
        
        response = self.llm.invoke(prompt)
        
        return {
            "raw_ocr": extracted_text,
            "structured": response.content
        }
```

### 10.2.4 视觉推理

```python
class VisualReasoningAgent:
    """视觉推理Agent"""
    
    def __init__(self, llm):
        self.llm = llm
    
    def reason_about_image(self, image_path, question):
        """视觉推理"""
        
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode()
        
        prompt = f"""
        看图并回答问题：
        
        问题：{question}
        
        请详细分析图片中的相关元素，给出推理过程。
        """
        
        response = self.llm.chat.completions.create(
            model="gpt-4-vision-preview",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}}
                ]
            }],
            max_tokens=500
        )
        
        return response.choices[0].message.content
```

## 10.3 图像生成Agent

### 10.3.1 文生图模型

```python
from openai import OpenAI

client = OpenAI()

# DALL-E 3 图像生成
response = client.images.generate(
    model="dall-e-3",
    prompt="一个穿着宇航服的猫在火星上，星空背景，写实风格",
    size="1024x1024",
    quality="standard",
    n=1
)

print(response.data[0].url)
```

### 10.3.2 Agent驱动图像生成

```python
class ImageGenerationAgent:
    """图像生成Agent - 迭代优化"""
    
    def __init__(self, llm, image_generator):
        self.llm = llm
        self.generator = image_generator
    
    def generate_with_feedback(self, concept, iterations=3):
        """迭代优化生成"""
        
        current_prompt = concept
        
        for i in range(iterations):
            # 生成图像
            image = self.generator.generate(current_prompt)
            
            # 评估图像
            feedback = self._evaluate(image, concept)
            
            if feedback["is_good"]:
                return image
            
            # 根据反馈改进Prompt
            current_prompt = self._improve_prompt(
                current_prompt, 
                feedback
            )
        
        return image
    
    def _evaluate(self, image, concept):
        """评估生成的图像"""
        
        # 使用VLM评估
        prompt = f"""
        评估以下图像是否符合概念：{concept}
        
        评分标准（1-10）：
        1. 与概念的匹配度
        2. 图像质量
        3. 美学价值
        
        输出JSON格式的评估结果：
        """
        
        # ...
    
    def _improve_prompt(self, prompt, feedback):
        """改进Prompt"""
        
        improvement_prompt = f"""
        改进以下图像生成Prompt：
        
        原始Prompt：{prompt}
        
        需要改进的地方：
        {chr(10).join(feedback['issues'])}
        
        改进后的Prompt：
        """
        
        return self.llm.invoke(improvement_prompt).content
```

### 10.3.3 品牌设计应用

```python
class BrandDesignAgent:
    """品牌设计Agent"""
    
    def __init__(self, llm, generator):
        self.llm = llm
        self.generator = generator
    
    def design_branding_kit(self, brand_name, industry, style_preferences):
        """设计品牌套装"""
        
        # 生成Logo
        logo_prompt = self._create_prompt(
            brand_name, 
            industry, 
            "logo",
            style_preferences
        )
        logo = self.generator.generate(logo_prompt)
        
        # 生成配色方案
        colors = self._generate_color_palette(brand_name, industry)
        
        # 生成品牌图案
        pattern_prompt = self._create_prompt(
            brand_name,
            industry,
            "pattern",
            style_preferences
        )
        pattern = self.generator.generate(pattern_prompt)
        
        return {
            "logo": logo,
            "colors": colors,
            "pattern": pattern,
            "guidelines": self._generate_guidelines(brand_name, colors)
        }
    
    def _create_prompt(self, brand_name, industry, element, style):
        """创建生成Prompt"""
        
        prompt = f"""
        {brand_name}品牌的{element}，
        行业：{industry}，
        风格：{style}
        
        要求：专业、现代、易识别
        """
        
        return self.llm.invoke(prompt).content
```

## 10.4 语音Agent

### 10.4.1 ASR语音识别

```python
import whisper

class ASRAgent:
    """语音识别Agent"""
    
    def __init__(self, model_size="base"):
        self.model = whisper.load_model(model_size)
    
    def transcribe(self, audio_path, language=None):
        """转录音频"""
        
        result = self.model.transcribe(
            audio_path,
            language=language,  # None表示自动检测
            verbose=False
        )
        
        return {
            "text": result["text"],
            "language": result["language"],
            "segments": result["segments"]
        }
```

### 10.4.2 TTS语音合成

```python
from openai import OpenAI

client = OpenAI()

class TTSAgent:
    """语音合成Agent"""
    
    def __init__(self):
        self.client = client
    
    def synthesize(self, text, voice="alloy", model="tts-1"):
        """合成语音"""
        
        response = self.client.audio.speech.create(
            model=model,
            voice=voice,
            input=text
        )
        
        # 保存音频文件
        output_path = "output.mp3"
        response.stream_to_file(output_path)
        
        return output_path
    
    def synthesize_with_style(self, text, style="newscast"):
        """带风格的语音合成"""
        
        # 使用tts-1-hd获得更高质量
        response = self.client.audio.speech.create(
            model="tts-1-hd",
            voice="nova",
            input=text,
            speed=1.0
        )
        
        return response
```

### 10.4.3 实时对话

```python
import queue
import sounddevice as sd

class RealtimeVoiceAgent:
    """实时语音对话Agent"""
    
    def __init__(self, asr, tts, llm):
        self.asr = asr
        self.tts = tts
        self.llm = llm
        self.audio_queue = queue.Queue()
    
    def start(self):
        """启动实时对话"""
        
        # 启动录音
        with sd.InputStream(callback=self._audio_callback):
            self._processing_loop()
    
    def _audio_callback(self, indata, frames, time, status):
        """音频回调"""
        self.audio_queue.put(indata.copy())
    
    def _processing_loop(self):
        """处理循环"""
        
        while True:
            # 收集音频
            audio_data = self._collect_audio()
            
            if len(audio_data) < 1.0:  # 少于1秒，跳过
                continue
            
            # 语音识别
            text = self.asr.transcribe(audio_data)
            
            # LLM处理
            response = self.llm.invoke(text)
            
            # 语音合成并播放
            audio_file = self.tts.synthesize(response)
            self._play_audio(audio_file)
```

### 10.4.4 延迟优化

```python
# 延迟优化策略

class OptimizedVoiceAgent:
    """优化的语音Agent"""
    
    def __init__(self):
        # 使用更快的模型
        self.asr = ASRAgent("tiny")  # tiny模型最快
        self.tts = "tts-1"           # 标准模型最快
    
    def streaming_response(self, text):
        """流式响应 - 减少感知延迟"""
        
        # 1. 快速确认（立即响应）
        self._play_quick_ack()
        
        # 2. 异步处理完整响应
        response = self.llm.invoke_async(text)
        
        # 3. 边生成边播放
        for chunk in response:
            self.tts.synthesize_chunk(chunk)
```

## 10.5 视频理解Agent

### 10.5.1 关键帧提取

```python
import cv2

class VideoKeyFrameExtractor:
    """视频关键帧提取"""
    
    def extract_keyframes(self, video_path, num_frames=10):
        """提取关键帧"""
        
        cap = cv2.VideoCapture(video_path)
        frames = []
        
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        interval = total_frames // num_frames
        
        for i in range(0, total_frames, interval):
            cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            ret, frame = cap.read()
            
            if ret:
                frames.append(frame)
        
        cap.release()
        
        return frames
    
    def extract_by_scene_change(self, video_path, threshold=30.0):
        """基于场景变化提取"""
        
        cap = cv2.VideoCapture(video_path)
        frames = []
        prev_frame = None
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            if prev_frame is not None:
                # 计算帧差
                diff = cv2.absdiff(prev_frame, frame)
                score = diff.mean()
                
                if score > threshold:
                    frames.append(frame)
            
            prev_frame = frame
        
        cap.release()
        
        return frames
```

### 10.5.2 长视频理解

```python
class VideoUnderstandingAgent:
    """视频理解Agent"""
    
    def __init__(self, llm):
        self.llm = llm
        self.frame_extractor = VideoKeyFrameExtractor()
    
    def understand_long_video(self, video_path, max_frames=20):
        """理解长视频"""
        
        # 提取关键帧
        frames = self.frame_extractor.extract_keyframes(
            video_path, 
            num_frames=max_frames
        )
        
        # 分析每帧
        frame_analyses = []
        
        for i, frame in enumerate(frames):
            analysis = self._analyze_frame(frame, f"第{i+1}帧")
            frame_analyses.append(analysis)
        
        # 整合理解
        summary = self._summarize_video(frame_analyses)
        
        return {
            "key_frames": len(frames),
            "summary": summary,
            "frame_analyses": frame_analyses
        }
    
    def _analyze_frame(self, frame, frame_id):
        """分析单帧"""
        
        # 编码为base64
        _, buffer = cv2.imencode('.jpg', frame)
        image_data = base64.b64encode(buffer).decode()
        
        prompt = f"描述{frame_id}中的场景"
        
        response = self.llm.chat.completions.create(
            model="gpt-4-vision-preview",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}}
                ]
            }]
        )
        
        return response.choices[0].message.content
```

## 10.6 多模态RAG

### 10.6.1 ColPali技术

**ColPali**是多模态检索的先进技术：

```python
from transformers import AutoModel
import torch

class ColPaliRetriever:
    """ColPali多模态检索"""
    
    def __init__(self):
        self.model = AutoModel.from_pretrained(
            "vidore/colpali-v1.2"
        )
        self.processor = AutoProcessor.from_pretrained(
            "vidore/colpali-v1.2"
        )
    
    def index_documents(self, image_paths):
        """索引图像文档"""
        
        embeddings = []
        
        for path in image_paths:
            # 加载图像
            image = Image.open(path).convert("RGB")
            
            # 编码
            inputs = self.processor(
                images=image, 
                return_tensors="pt"
            )
            
            with torch.no_grad():
                embedding = self.model(**inputs).last_hidden_state
            
            embeddings.append(embedding)
        
        return embeddings
    
    def search(self, query, image_embeddings, k=5):
        """检索"""
        
        # 编码查询
        inputs = self.processor(
            text=[query],
            return_tensors="pt"
        )
        
        with torch.no_grad():
            query_embedding = self.model(**inputs).last_hidden_state
        
        # 计算相似度
        scores = self._compute_similarity(
            query_embedding, 
            image_embeddings
        )
        
        # 返回top-k
        top_k = sorted(
            enumerate(scores), 
            key=lambda x: x[1], 
            reverse=True
        )[:k]
        
        return top_k
```

### 10.6.2 跨模态检索

```python
class CrossModalRetriever:
    """跨模态检索"""
    
    def __init__(self, image_index, text_index):
        self.image_index = image_index
        self.text_index = text_index
    
    def search_by_text(self, query, k=5):
        """文本查询图像"""
        
        # 检索相关文本
        text_results = self.text_index.search(query, k=k)
        
        # 获取关联的图像
        images = []
        
        for result in text_results:
            if "image_path" in result.metadata:
                images.append(result.metadata["image_path"])
        
        return images
    
    def search_by_image(self, image_path, k=5):
        """图像查询文本"""
        
        # 使用CLIP计算图像特征
        image_features = self._encode_image(image_path)
        
        # 检索相关文本
        results = self.text_index.search_by_embedding(
            image_features, 
            k=k
        )
        
        return results
```

## 本章小结

本章介绍了多模态Agent的开发能力。

**多模态大模型基础**：VLM将视觉Encoder与LLM结合，实现图像理解。GPT-4V、Claude 3.5、 Gemini等模型各有特点。

**视觉理解Agent**：包括图像理解、文档理解、OCR增强、视觉推理等能力，可应用于多种场景。

**图像生成Agent**：结合LLM的迭代优化能力，可以实现高质量的图像生成和品牌设计应用。

**语音Agent**：ASR和TTS技术使得语音交互成为可能，实时对话需要关注延迟优化。

**视频理解Agent**：关键帧提取和长视频理解让Agent具备视频内容分析能力。

**多模态RAG**：ColPali等技术支持跨模态检索，为构建多模态知识库提供了基础。

## 思考题

1. 多模态Agent与纯文本Agent相比，在架构设计上需要考虑哪些特殊因素？
2. 在实时语音对话场景中，如何平衡响应延迟和回答质量？
3. 如何设计一个能够同时处理文本、图像、视频的Agent系统？

## 实践作业

**基础任务**：使用GPT-4V实现一个简单的图像分析Agent，能够描述图片内容并回答问题。

**进阶任务**：构建一个支持语音交互的Agent，结合ASR、TTS和LLM实现完整的语音对话系统。

## 延伸阅读

1. **[入门]** [GPT-4V System Card](https://openai.com/research/gpt-4v-system-card)
2. **[进阶]** [LLaVA: Large Language and Vision Assistant](https://arxiv.org/abs/2304.08485)
3. **[高级]** [ColPali: Efficient Document Retrieval](https://arxiv.org/abs/2407.01449)
