# Image Extract Prompt (Vision LLM)

이 문서는 `src/services/image_stock_extractor.py`의 `EXTRACT_PROMPT` 전체 내용을 기록하여, PR 리뷰 시 지시문의 효과를 평가할 수 있도록 합니다.

**EXTRACT_PROMPT를 수정할 때**: 이 파일도 함께 업데이트하고, PR 설명에 전체 변경 사항(before/after)을 보여 주어 리뷰어가 code+name+confidence 추출에 대한 개선 정도를 평가할 수 있도록 하세요. 아래 Prompt는 프로그램이 Vision LLM에 그대로 전송하는 리터럴이므로 원문(중국어)을 유지합니다.

---

## 현재 Prompt(전체)

```
请分析这张股票市场截图或图片，提取其中所有可见的股票代码及名称。

重要：若图中同时显示股票名称和代码（如自选股列表、ETF 列表），必须同时提取两者，每个元素必须包含 code 和 name 字段。

输出格式：仅返回有效的 JSON 数组，不要 markdown、不要解释。
每个元素为对象：{"code":"股票代码","name":"股票名称","confidence":"high|medium|low"}
- code: 必填，股票代码（A股6位、港股5位、美股1-5字母、ETF 如 159887/512880）
- name: 若图中有名称则必填（如 贵州茅台、银行ETF、证券ETF），与代码一一对应；仅当图中确实无名称时可省略
- confidence: 必填，识别置信度，high=确定、medium=较确定、low=不确定

示例（图中同时有名称和代码时）：
- 个股：600519 贵州茅台、300750 宁德时代
- 港股：00700 腾讯控股、09988 阿里巴巴
- 美股：AAPL 苹果、TSLA 特斯拉
- ETF：159887 银行ETF、512880 证券ETF、512000 券商ETF、512480 半导体ETF、515030 新能源车ETF

输出示例：[{"code":"600519","name":"贵州茅台","confidence":"high"},{"code":"159887","name":"银行ETF","confidence":"high"}]

禁止只返回代码数组如 ["159887","512880"]，必须使用对象格式。若未找到任何股票代码，返回：[]
```
