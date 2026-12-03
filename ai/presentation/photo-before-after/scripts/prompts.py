"""학습 전 비교에 쓰는 서비스 첫 버전(3740af7f)의 주제 문장."""

TOPICS = ["LANDSCAPE", "FOOD", "PEOPLE", "OTHER"]
PROMPTS = {
 "LANDSCAPE": ["an outdoor photo of a landscape", "an outdoor photo of scenery with sky, sea or mountains", "an outdoor photo of a city street and buildings"],
 "FOOD": ["a close-up photo of a dish of food", "a photo of a meal on a table", "a photo of coffee and dessert"],
 "PEOPLE": ["a photo of people", "a selfie of a person", "a group photo of friends", "a photo of people eating together at a table", "a selfie of a person holding food"],
 "OTHER": ["a photo of a receipt or document", "a screenshot of a phone screen", "a photo of a ticket or sign", "a photo of a restaurant menu with prices",
           "a photo of a sign with printed text", "a photo of an indoor room interior", "a photo of a hotel room interior",
           "a photo of a museum or gallery interior", "a photo of the interior of a shop, cafe or train"],
}

# 서비스 맨 첫 버전(921602bd). 실내 문장이 없고 풍경 문장에 'outdoor'가 없다
PROMPTS_V1 = {
 "LANDSCAPE": ["a photo of a landscape", "a photo of scenery with sky, sea or mountains", "a photo of a city street and buildings"],
 "FOOD": ["a close-up photo of a dish of food", "a photo of a meal on a table", "a photo of coffee and dessert"],
 "PEOPLE": ["a photo of people", "a selfie of a person", "a group photo of friends", "a photo of people eating together at a table",
            "a selfie of a person holding food"],
 "OTHER": ["a photo of a receipt or document", "a screenshot of a phone screen", "a photo of a ticket or sign",
           "a photo of a restaurant menu with prices", "a photo of a sign with printed text"],
}
