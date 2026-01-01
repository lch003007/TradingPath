#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""修復JWT token錯誤訊息的編碼問題"""

file_path = 'src/contexts/stock_pool/api/routes.py'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 修復所有JWT token錯誤訊息
# 查找所有包含 "JWT token" 且後面有亂碼的行
import re

# 匹配模式：JWT token 後面跟著任意字符直到括號或引號結束
patterns = [
    (r'"JWT token [^"]*?\)', '"JWT token 無效或過期")'),
    (r'"JWT token [^"]*?\?[^"]*?"', '"JWT token 無效或過期"'),
]

for pattern, replacement in patterns:
    content = re.sub(pattern, replacement, content)

# 直接替換常見的亂碼模式
content = content.replace('"JWT token ?⊥???', '"JWT token 無效或過期"')
content = content.replace('JWT token ?⊥???)', 'JWT token 無效或過期")')

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed JWT token encoding issues')

