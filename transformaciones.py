import cv2 as cv
img = cv.imread('/Users/emilianodiaz/Desktop/IA/juan.jpg')

redimension = cv.resize(img, (400, 300))

girar = cv.flip(img,1)

altura, ancho = img.shape[:2]
centro = (ancho // 2, altura // 2)

matriz_rotacion = cv.getRotationMatrix2D(centro, angle=45, scale=1.0)

rotacion = cv.warpAffine(img, matriz_rotacion, (ancho, altura))

cv.imshow('img', girar)
cv.waitKey(0)
cv.destroyAllWindow()