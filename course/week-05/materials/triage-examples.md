# 판단이 갈리는 문의의 분류 예시

`triage-criteria.md`의 기준만으로는 판단이 갈리는 문의를 팀이 어떻게 분류하는지 보여 주는 예시 네 건입니다. 예시의 문의는 이 예시를 위해 만든 것이며 `data/tickets/tickets.json`에는 없습니다.

## 예시 X-1

문의: "지난주에 반품한 선풍기 환불이 아직 안 들어왔어요. 그리고 다른 주문으로 산 책상은 언제 오나요?"

```json
{"ticket_id": "X-1", "category": "refund", "urgency": "normal", "reason": "요청이 환불 진행 상황과 배송 일정 두 개입니다. 요청이 여러 개면 refund, exchange, shipping, general 순서로 앞에 오는 값 하나를 고릅니다. 환불 금액이 300,000원 이하이고 다른 조건에도 해당하지 않습니다."}
```

## 예시 X-2

문의: "어제 산 청소기 가격이 오늘 30,000원 내렸네요. 차액을 돌려받을 수 있나요?"

```json
{"ticket_id": "X-2", "category": "general", "urgency": "normal", "reason": "'돌려받다'라는 말이 있지만 상품을 반품하는 환불이 아니라 가격 차이를 보상해 달라는 요청이므로 refund가 아닙니다. 정책에 없는 요청이지만 urgent 조건에는 해당하지 않습니다."}
```

## 예시 X-3

문의: "받은 이불을 부모님 댁으로 다시 보내 줄 수 있나요? 택배비는 제가 낼게요."

```json
{"ticket_id": "X-3", "category": "shipping", "urgency": "normal", "reason": "이미 받은 상품을 다른 곳으로 다시 보내 달라는 요청은 배송에 관한 요청이므로 shipping입니다. 정책에 처리 방법이 없어도 urgent 조건에는 해당하지 않습니다."}
```

## 예시 X-4

문의: "세 번째 문의입니다. 오늘 안에 답이 없으면 정말 화가 날 것 같아요. 주문한 의자가 아직 배송 중으로만 나와요."

```json
{"ticket_id": "X-4", "category": "shipping", "urgency": "normal", "reason": "말투가 강하고 기한을 말했지만 상담원 연결 요청이나 외부 기관 언급이 없고, 배송 중인 주문의 일정 문의이므로 normal입니다."}
```
