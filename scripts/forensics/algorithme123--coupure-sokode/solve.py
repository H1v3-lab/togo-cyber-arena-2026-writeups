import base64
s='jzbvirt3omygwmdegnpwi3ttl4zxqzrrnrpxa3buoqzti5lypu'.upper()
print(base64.b32decode(s+'='*(-len(s)%8)))