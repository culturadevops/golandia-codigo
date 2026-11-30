-- El servidor de «¿Go o Haskell?» (golandia 983). Mismo contrato que toda la serie «¿Go o X? Lo medí»:
-- /suma (CPU) y /trabajo (20.000 objetos, mapa, orden y JSON armado a mano), con el mismo resultado que el
-- servidor de Go (recursos/pruebas-go-java-revancha/go/main.go). Warp + WAI, el servidor de facto de Haskell.
--
-- Se compila con -threaded -rtsopts: el número de núcleos lo decide el RTS (GHCRTS="-N2", "-N", ...).
-- Sin nada, el RTS con hilos arranca con UNA capacidad: un núcleo.
--
-- Haskell es perezoso: todo lo que se cronometra se fuerza ANTES de leer el reloj (el mapa con foldl',
-- el orden con length, el total con !), para que «ns» mida el trabajo y no la promesa de hacerlo.
{-# LANGUAGE OverloadedStrings, BangPatterns #-}
module Main (main) where

import Control.Concurrent (getNumCapabilities)
import Control.Exception (evaluate)
import qualified Data.ByteString.Builder as BB
import qualified Data.ByteString.Char8 as B
import qualified Data.HashMap.Strict as HM
import Data.List (foldl', sortBy)
import Data.Ord (comparing)
import qualified Data.Text as T
import qualified Data.Text.Encoding as TE
import Data.Word (Word64)
import GHC.Clock (getMonotonicTimeNSec)
import GHC.Conc (getNumProcessors)
import Network.HTTP.Types (status200, status404)
import Network.Wai (Application, pathInfo, queryString, responseBuilder, responseLBS)
import Network.Wai.Handler.Warp (defaultSettings, runSettings, setBeforeMainLoop, setPort)
import System.Environment (lookupEnv)
import System.IO (hPutStrLn, stderr)

data Item = Item { itemId :: !Int, itemNombre :: !T.Text, itemValor :: !Int }

suma :: Int -> Word64
suma n = go 1 0
  where
    lim = fromIntegral n :: Word64
    go !i !s
      | i > lim = s
      | otherwise = go (i + 1) (s + (i * i) `mod` 1000003)

-- La misma suma con `rem` en vez de `mod` (para números sin signo dan lo mismo). Solo la usa SUMA=rem, que mide
-- extra_go_vs_x_2026_11_28.py; sin la variable, /suma usa `mod`, lo idiomático.
sumaRem :: Int -> Word64
sumaRem n = go 1 0
  where
    lim = fromIntegral n :: Word64
    go !i !s
      | i > lim = s
      | otherwise = go (i + 1) (s + (i * i) `rem` 1000003)

trabajo :: Int -> (Int, Int, [Item])
trabajo n =
  let m = foldl' (\acc i -> let nom = T.pack ("item-" ++ show i)
                            in HM.insert nom (Item i nom ((i * 7919) `mod` 1000)) acc)
                 HM.empty [0 .. n - 1]
      lista = sortBy (comparing (\it -> (itemValor it, itemId it))) (HM.elems m)
      !total = foldl' (\a it -> a + itemValor it) 0 lista
      !largo = length lista
  in (total, largo, lista)

num :: [(B.ByteString, Maybe B.ByteString)] -> Int
num q = case lookup "n" q of
  Just (Just v) | Just (k, _) <- B.readInt v -> k
  _ -> 0

json :: BB.Builder -> BB.Builder
json = id

app :: (Int -> Word64) -> Application
app fsuma req responder = case pathInfo req of
  ["suma"] -> do
    let n = num (queryString req)
    t0 <- getMonotonicTimeNSec
    s <- evaluate (fsuma n)
    t1 <- getMonotonicTimeNSec
    responder $ responseBuilder status200 cabecera $
      "{\"lang\":\"haskell\",\"n\":" <> BB.intDec n <> ",\"suma\":" <> BB.word64Dec s
        <> ",\"ns\":" <> BB.word64Dec (t1 - t0) <> "}"
  ["trabajo"] -> do
    let n = num (queryString req)
    t0 <- getMonotonicTimeNSec
    (total, _, lista) <- evaluate (trabajo n)
    let primeros = take 50 lista
        uno it = "{\"id\":" <> BB.intDec (itemId it) <> ",\"nombre\":\"" <> BB.byteString (TE.encodeUtf8 (itemNombre it))
                 <> "\",\"valor\":" <> BB.intDec (itemValor it) <> "}"
        cuerpo = mconcat (zipWith (\k it -> (if k > (0 :: Int) then "," else "") <> uno it) [0 ..] primeros)
    t1 <- getMonotonicTimeNSec
    responder $ responseBuilder status200 cabecera $ json $
      "{\"lang\":\"haskell\",\"n\":" <> BB.intDec n <> ",\"total\":" <> BB.intDec total <> ",\"primeros\":["
        <> cuerpo <> "],\"ns\":" <> BB.word64Dec (t1 - t0) <> "}"
  _ -> responder $ responseLBS status404 [] ""
  where cabecera = [("Content-Type", "application/json")]

main :: IO ()
main = do
  t0 <- getMonotonicTimeNSec
  nucleos <- getNumProcessors
  caps <- getNumCapabilities
  rts <- lookupEnv "GHCRTS"
  modo <- lookupEnv "SUMA"
  let fsuma = if modo == Just "rem" then sumaRem else suma
  let listo = do
        t1 <- getMonotonicTimeNSec
        hPutStrLn stderr $ "LISTO_EN_MS " ++ show (fromIntegral (t1 - t0) / 1e6 :: Double) ++ " NUCLEOS " ++ show nucleos
          ++ " CAPACIDADES " ++ show caps ++ " GHCRTS " ++ maybe "(sin)" id rts
  runSettings (setPort 8080 (setBeforeMainLoop listo defaultSettings)) (app fsuma)
