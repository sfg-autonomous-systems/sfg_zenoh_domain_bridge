# SFG Zenoh Domain Bridge

Bridges ROS 2 topics, services and actions between two ROS domain IDs when using [`rmw_zenoh`](https://github.com/ros2/rmw_zenoh).

The typical setup is several robots that each run in their own **local domain** and share selected topics, services and actions through one **global domain**. Each robot runs one bridge:

```mermaid
flowchart LR
    subgraph robot_x [Robot X]
        local_x([Local Domain 23]) <--> bridge_x[Bridge]
    end
    subgraph robot_y [Robot Y]
        bridge_y[Bridge] <--> local_y([Local Domain 35])
    end
    bridge_x <--> global([Global Domain 0])
    global <--> bridge_y
```

## Installation

Install the bridge corresponding to your ROS version. It requires Python 3.10 or newer, but no ROS installation:

| ROS Version | Command                                                                                           |
| :---------: | ------------------------------------------------------------------------------------------------- |
|   Kilted    | `pip install "git+https://github.com/sfg-autonomous-systems/sfg_zenoh_domain_bridge.git@kilted"`  |
|   Lyrical   | `pip install "git+https://github.com/sfg-autonomous-systems/sfg_zenoh_domain_bridge.git@lyrical"` |

## Usage

1. Start a Zenoh router on the same host, e.g. with `ros2 run rmw_zenoh_cpp rmw_zenohd`. To bridge between hosts, connect their routers as described in the [`rmw_zenoh` documentation](https://github.com/ros2/rmw_zenoh#connecting-multiple-hosts).
2. Start the bridge with the local domain ID:
   ```bash
   ROS_DOMAIN_ID=23 sfg-zenoh-domain-bridge
   ```
   Add `--log-level DEBUG` to see what is being bridged.

> [!important]
> Run exactly **one** bridge per local domain. Two bridges with the same name deliver every message twice. Two bridges with different names forward each other's messages in an endless loop.

## Configuration

The bridge is configured through environment variables:

| Environment Variable       | Description                                                                                                        |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| `ROS_DOMAIN_ID`            | Local domain ID, unless the bridge config sets `local_domain_id`.                                                  |
| `ZENOH_BRIDGE_CONFIG_URI`  | Path to the bridge config (see [Bridge Config Format](#bridge-config-format)).                                     |
| `ZENOH_SESSION_CONFIG_URI` | Path to a Zenoh session config that replaces the included one (see [Zenoh Session Config](#zenoh-session-config)). |

### Bridge Config Format

The bridge config is a YAML file, for example:

```yaml
# ID of the domain shared by all robots.
global_domain_id: 0
# ID of the robot's own domain. Must differ from the global domain ID.
local_domain_id: 23
# Node name under which the bridge appears in ROS.
bridge_name: robot_x_bridge
# Regular expressions for the topics, services and actions to bridge. Each one must match
# the full name, including the namespace. Replaces the default list.
bridged_fqns:
  - /global/.*
  - /robot_[a-z]+/odom
```

Missing keys fall back to their default values. Please refer to [`bridge_config.py`](sfg_zenoh_domain_bridge/bridge_config.py) for the defaults.

### Zenoh Session Config

If you need your own session config, base it on the [included one](sfg_zenoh_domain_bridge/config/DEFAULT_RMW_ZENOH_SESSION_CONFIG.json5) and keep the following settings:

| Setting              | Value        | Reason                                                                                                   |
| -------------------- | ------------ | -------------------------------------------------------------------------------------------------------- |
| `timestamping`       | Enabled      | Required to bridge transient local topics such as `/tf_static`.                                          |
| `scouting/multicast` | Disabled     | Otherwise, the bridge connects directly to other hosts, which can make ROS nodes there hang on shutdown. |
| `connect/endpoints`  | Local router | With multicast scouting disabled, the bridge only finds the router through this setting.                 |

## Behavior and Limitations

- Topics are only bridged while there is a publisher in one domain and a subscriber in the other. Services are bridged as soon as a server exists.
- If publishers and subscribers of a topic use different QoS settings, the bridge uses the most demanding combination. The topic is briefly interrupted when this combination changes.
