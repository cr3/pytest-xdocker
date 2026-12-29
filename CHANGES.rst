Version 0.7.1
-------------

-   Require projects to define compose_env.

Version 0.7.0
-------------

-   Add compose fixtures and --compose-no-build.

Version 0.6.3
-------------

-   Ship type hints with a py.typed marker, and type check with mypy.
-   Add get_compose_project_name and the compose_project_name fixture.

Version 0.6.2
-------------

-   Report compose's output when xdocker fails to start a service.
-   Stop waiting for a process's pattern once the process exits.

Version 0.6.1
-------------

-   Return the subnet of an existing network from get_open_subnet.

Version 0.6.0
-------------

-   Add get_open_subnet.

Version 0.5.1
-------------

-   Exclude psutil 7.2.2.

Version 0.5.0
-------------

-   Add build and pull to ComposeServer.

Version 0.4.2
-------------

-   Default ComposeServer project to the one compose picks.

Version 0.4.1
-------------

-   Default ComposeServer project to the root directory name.

Version 0.4.0
-------------

-   Use compose up instead of compose run.
-   Follow the whole container log the first time in xdocker.

Version 0.3.1
-------------

-   Fix DockerContainer caching a stale inspect.

Version 0.3.0
-------------

-   Add ComposeServer and find_compose_files.
-   Replace DockerContainer.exposed_ip with DockerContainer.ip.
-   Deprecate Python 3.10, add Python 3.15.

Version 0.2.9
-------------

Released 2025-05-20

-   Add docker up.

Version 0.2.8
-------------

Released 2025-03-27

-   Replace poetry with uv

Version 0.2.7
-------------

Released 2025-12-08

-   Bump pytest to 9.0.0

Version 0.2.6
-------------

Released 2025-12-04

-   Replace netifaces with netifaces2

Version 0.2.5
-------------

Released 2025-06-10

-   Bump pytest to 8.0.0

Version 0.2.4
-------------

Released 2025-03-23

-   Bump attrs to 25.3.0

Version 0.2.3
-------------

Released 2025-03-07

-   Fix --file docker compose option.
-   Fix docker command unit test.

Version 0.2.2
-------------

Released 2025-03-07

-   Add --file docker compose option.

Version 0.2.1
-------------

Released 2025-01-22

-   Add --env-file docker compose option.

Version 0.2.0
-------------

Released 2025-01-22

-   Replace docker-xrun with xdocker for compose.
-   Add --env-file docker [compose] run option.

Version 0.1.3
-------------

Released 2025-01-14

-   Add timeout to process data.

Version 0.1.2
-------------

Released 2025-01-12

-   Add docker compose run command.

Version 0.1.1
-------------

Released 2025-01-12

-   Add docker compose command.

Version 0.1.0
-------------

Released 2025-01-03

-   Initial release.
