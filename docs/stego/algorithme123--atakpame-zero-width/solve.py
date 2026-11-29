import re,sys
h=open(sys.argv[1],encoding='utf-8').read()
a=re.search(r'<p id="annonce">(.*?)</p>',h,re.S).group(1)
bits=''.join('0' if c=='​' else '1' for c in a if c in '​‌')
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits)//8*8,8)))
