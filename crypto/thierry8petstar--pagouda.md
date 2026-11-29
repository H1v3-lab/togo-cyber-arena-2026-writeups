# thierry8petstar--pagouda — RSA common modulus attack

**Flag : `NCTF{REDACTED}`**

## Énoncé
Deux services RSA chiffrent exactement le même message `m`, avec le même module `n` mais des exposants publics différents. Retrouver le message.

## Données (`files/output.txt`)
```
n  = 7499027437601565977864356095694483433479930810961159120237637710631729337623359830043602915231854633538674122625284101672052019546896746797287179939223039
e1 = 65537
c1 = 76170697653785179566211201087620362956127147306765341899877897290193860551344071740514157028781605221332789691700583076363478061234306007986307946866996
e2 = 17
c2 = 6886678710063052141015740251261792986001069510948589610331658187829834583964606219702331466609649935786414584521106386308999093251128057617415018436284827
```

## Vulnérabilité
Un même message chiffré sous un **module `n` commun** avec deux exposants publics **coprimes** (`gcd(e1, e2) = gcd(65537, 17) = 1`) se casse sans factoriser `n` : c'est l'**attaque common modulus**.

Euclide étendu donne `a, b` tels que `a·e1 + b·e2 = 1`. Comme `c1 = m^e1` et `c2 = m^e2 (mod n)` :

```
c1^a · c2^b = m^(a·e1 + b·e2) = m^1 = m   (mod n)
```

`b` étant négatif, on remplace `c2^b` par `(c2^{-1} mod n)^{|b|}`.

## Résolution
```bash
python3 -I solve.py
```
Sortie :
```
m = REDACTED
bytes = b'NCTF{REDACTED}'
```

## Flag
`NCTF{REDACTED}`