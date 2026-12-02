# v56-38 : une colonne qui compte des visiteurs (« Visiteurs ayant vu 3 pages vues ou plus ») reste un taux, même si son nom contient « pages vues » ou « quantité ».
s=open('repo/calculateur-sequentiel-v56-37.html',newline='').read()
a="if(!na&&/quantit|pages? vues|nombre de pages/.test(N[i]))na='volume';"
assert s.count(a)==1
s=s.replace(a,"if(!na&&/quantit|pages? vues|nombre de pages/.test(N[i])&&!/visiteur|visitor|utilisateur|\\busers?\\b|acheteur|client/.test(N[i]))na='volume';")
assert s.count('v56.37')==1
s=s.replace('v56.37','v56.38')
open('repo/calculateur-sequentiel-v56-38.html','w',newline='').write(s);print(len(s))
