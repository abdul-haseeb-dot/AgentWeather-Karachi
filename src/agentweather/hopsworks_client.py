"""All Hopsworks code lives in this file."""
import hopsworks

from agentweather.config import CONFIG, get_secret


def get_feature_store():
    project = hopsworks.login(
        host=get_secret("HOPSWORKS_HOST"),
        port=int(get_secret("HOPSWORKS_PORT")),
        project=get_secret("HOPSWORKS_PROJECT"),
        api_key_value=get_secret("HOPSWORKS_API_KEY"),
    )
    return project.get_feature_store()


def save(group_key, df):
    """Save rows into one of the feature groups listed in config.yaml."""
    settings = CONFIG["hopsworks"]["feature_groups"][group_key]
    group = get_feature_store().get_or_create_feature_group(
        name=settings["name"],
        version=settings["version"],
        primary_key=settings["primary_key"],
        event_time=settings["event_time"],
        time_travel_format="HUDI",  # "DELTA" failed to write from this laptop
        stream=True,
    )
    group.insert(df)