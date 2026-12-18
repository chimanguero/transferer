# ADR 0026 - Ingreso con usuario y contraseña, sin segundo paso

Estado: aceptado
Fecha: 2026-12-18
Reemplaza: ADR 0021, en el segundo paso

## Contexto

R23 y R25 pedían un segundo paso obligatorio para la manager, el dueño y el
administrador: una llave de acceso con la huella o el PIN del equipo, o códigos de
recuperación. El ADR 0021 lo implementó con django-allauth.

Al dar de alta el primer usuario real, registrar la llave resultó demasiado para la
manager, el dueño y quien los ayuda. Es una empresa de seis personas (R21). El ingreso ya
tiene un límite de intentos por usuario y por dirección (RNF9), que frena la prueba de
contraseñas por fuerza bruta. Los usuarios los da de alta el administrador.

## Opciones consideradas

- **Usuario y contraseña, sin segundo paso.** Lo más simple. La defensa es el límite de
  intentos y la contraseña.
- **Segundo paso obligatorio del ADR 0021.** Descartada por la dificultad de uso.
- **Segundo paso solo para el administrador.** Descartada. El administrador ya entra
  solo por la red privada (R26).

## Decisión

El ingreso a la aplicación web es con usuario y contraseña, para todos los roles. No hay
segundo paso.

Reglas operativas:

- **Contraseña.** 8 caracteres como mínimo, con letras y números.
- **Intentos fallidos.** Siguen el límite por usuario y por dirección (RNF9, ADR 0021).
- **Contraseña provisional.** Sigue: después del alta o de un restablecimiento, se cambia
  antes de entrar (CU-01.03).
- **Administrador.** Sigue entrando solo desde la red privada (R26).
- **Llaves registradas.** Las que ya existen quedan en la base, sin uso. Las pantallas del
  segundo paso no existen.
- **Código.** django-allauth sigue para el ingreso y las sesiones. Su módulo del segundo
  paso queda instalado y desactivado, para poder volver atrás sin migraciones.

## Consecuencias

- **Riesgo aceptado.** Una contraseña filtrada o adivinada alcanza para entrar como ese
  usuario. Los datos de pasajeros quedan expuestos hasta que se cambie la contraseña. Una
  copia restaura los datos, pero no deshace una filtración (Ley 25.326).
- **Documentos.** R23, R25, RF1.1 y CU-01.01 dejan de pedir el segundo paso. RF1.2,
  RF1.9, CU-01.02 y CU-01.08 quedan suspendidos.
- **Capacitación.** No hay llaves que registrar ni códigos que imprimir.

## Se reabre si

- Hay un ingreso indebido o una contraseña filtrada.
- Los usuarios piden entrar con huella.
