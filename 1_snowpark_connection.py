print("🚀 --- THE SCRIPT IS RUNNING! ---")

from snowflake.snowpark import Session

#configuration
connection_parameters = {
    "account" : "WIWLZTA-IN63905",
    "user" : "ANDREABALDUCCI4",
    "authenticator" : "externalbrowser",
    "role" : "ACCOUNTADMIN",
    "warehouse" : "COMPUTE_WH",
    "database" : "DUNNHUMBY_DB",
    "schema" : "PUBLIC",
    "authenticator": "snowflake"
}

def get_snowflake_session():
    print("Attempting to connect to Snowflake")
    try:
        session = Session.builder.configs(connection_parameters).create()
        print("Connection successfully established!!")
        return session
    except Exception as ex:
        print("Error connection:")
        print(ex)
        return None

if __name__ == "__main__":
    session = get_snowflake_session()

    if session:
        current_db = session.get_current_database()
        print(f"Currently connected to database: {current_db}")

        try:
            df_training = session.table("ML_TRAINING_DATA")
            print(f" Table ML_TRAINING_DATA successfully linked! Columns found: {len(df_training.columns)}")
        except Exception as ex:
            print(" Error finding the table. Are you sure you created it?")
            print(ex)

    



