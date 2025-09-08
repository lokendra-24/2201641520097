\# Logging Middleware (Python)



Reusable logger to send logs to the Test Server.



\## Env Variables

\- `LOGGER\_BASE\_URL` e.g. `http://20.244.56.144/evaluation-service`

\- `LOGGER\_ACCESS\_TOKEN` Bearer token from `/evaluation-service/auth`

\- `LOGGER\_TIMEOUT` (optional, default 5)



\## Usage

```python

from pylogger import init\_logger, log



init\_logger(

&nbsp;   base\_url="http://20.244.56.144/evaluation-service",

&nbsp;   access\_token="<YOUR\_ACCESS\_TOKEN>"

)



res = log(

&nbsp;   stack="backend",

&nbsp;   level="info",

&nbsp;   package="service",

&nbsp;   message="service started"

)

print(res)



