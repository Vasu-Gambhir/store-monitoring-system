import uvicorn

def main():
    # Just some startup info, keeping it simple for now (maybe swap to logging later)
    print(">>> Spinning up Store Monitoring API...")
    print("Check here: http://localhost:8000")
    print("Docs: http://localhost:8000/docs")

    # reload=True helps during dev, wouldn't use in prod
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

if __name__ == "__main__":
    main()
