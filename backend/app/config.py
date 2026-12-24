from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "Smart-Campus Telemetry API"
    APP_VERSION: str = "1.0.0"
    API_PREFIX: str = "/api/v1"

    AWS_ENABLED: bool = False
    AWS_REGION: str = "ap-south-1"

    CAMPUS_BUILDINGS_TABLE: str = "CampusBuildings"
    CAMPUS_ROOMS_TABLE: str = "CampusRooms"
    CAMPUS_SENSORS_TABLE: str = "CampusSensors"
    TELEMETRY_READINGS_TABLE: str = "TelemetryReadings"
    CAMPUS_ALERTS_TABLE: str = "CampusAlerts"
    FACILITY_SCORECARDS_TABLE: str = "FacilityScorecards"
    APPLICATION_AUDIT_LOGS_TABLE: str = "ApplicationAuditLogs"

    SQS_TELEMETRY_QUEUE_URL: str = ""
    SNS_ALERTS_TOPIC_ARN: str = ""


settings = Settings()
