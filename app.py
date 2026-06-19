import sqlite3
from flask import Flask, render_template, request, redirect
app = Flask(__name__)
def init_db():

    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS channels (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            channel_name TEXT
        )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS videos (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        channel_id INTEGER,

        title TEXT, views INTEGER,
        likes INTEGER,dislikes INTEGER

    )
""")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS comments (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        video_id INTEGER,

        commenter TEXT,

        comment TEXT

    )
""")

    conn.commit()

    conn.close()

    
init_db()
@app.route("/", methods=["GET","POST"])
def home():
    if request.method == "POST":
        channel = request.form["channel_name"]


        conn = sqlite3.connect("database.db")

        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO channels(channel_name) VALUES (?)",
            (channel,)
        )

        conn.commit()

        conn.close()
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM channels")

    chan = cursor.fetchall()


    conn.close()
    
    return render_template("index.html", channels=chan)


@app.route("/channel/<int:id>", methods=["GET", "POST"])
def channel(id):
    if request.method == "POST":
        title = request.form["title"]
        conn = sqlite3.connect("database.db")

        cursor = conn.cursor()

        cursor.execute(
    """
    INSERT INTO videos(channel_id, title,views,likes,dislikes)
    VALUES (?, ?,?,?,?)
    """,
    (id, title,0,0,0)
)

        conn.commit()

        conn.close()
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    search = request.args.get("search")
    if search:

        cursor.execute(
        """
        SELECT * FROM videos
        WHERE channel_id=?
        AND title LIKE ?
        """,
        (id, f"%{search}%")
    )

    else:

        cursor.execute(
        """
        SELECT * FROM videos
        WHERE channel_id=?
        """,
        (id,)
    )

    vids = cursor.fetchall()


    conn.close()
    
    return render_template(
    "channel.html",
    videos=vids,
    channel_id=id
)
@app.route("/watch/<int:id>")
def watch(id):

    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE videos
        SET views = views + 1
        WHERE id=?
        """,
        (id,)
    )

    conn.commit()

    conn.close()

    return redirect(f"/video/{id}")
@app.route("/video/<int:id>", methods=["GET", "POST"])
def video(id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    if request.method == "POST":

        commenter = request.form["commenter"]
        comment = request.form["comment"]

        cursor.execute(
            """
            INSERT INTO comments(commenter, comment, video_id)
            VALUES (?, ?, ?)
            """,
            (commenter, comment, id)
        )

        conn.commit()

    cursor.execute(
        "SELECT * FROM videos WHERE id=?",
        (id,)
    )

    video = cursor.fetchone()

    cursor.execute(
        "SELECT * FROM comments WHERE video_id=?",
        (id,)
    )

    coms = cursor.fetchall()

    conn.close()

    return render_template(
        "video.html",
        comments=coms,
        video=video
    )
@app.route("/delete_video/<int:id>")
def delete_video(id):
    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()
    cursor.execute(
    "SELECT channel_id FROM videos WHERE id=?",
    (id,)
)
    row = cursor.fetchone()
    channel_id = row[0]

    cursor.execute(
        "DELETE FROM videos WHERE id=?",
        (id,)
    )

    conn.commit()

    conn.close()

    return redirect(f"/channel/{channel_id}")

@app.route("/delete_comment/<int:id>")
def delete_comment(id):
    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()
    cursor.execute(
    "SELECT video_id FROM comments WHERE id=?",
    (id,)
)
    row = cursor.fetchone()
    video_id = row[0]

    cursor.execute(
        "DELETE FROM comments WHERE id=?",
        (id,)
    )

    conn.commit()

    conn.close()

    return redirect(f"/video/{video_id}")
@app.route("/edit_video/<int:id>", methods=["GET", "POST"])
def edit_video(id):
    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()

    if request.method == "POST":

        title = request.form["title"]
        cursor.execute(
    "SELECT channel_id FROM videos WHERE id=?",
    (id,)
)
        row = cursor.fetchone()
        channel_id = row[0]


        cursor.execute(
            "UPDATE videos SET title=? WHERE id=?",
            (title,id)
        )

        conn.commit()

        conn.close()

        return redirect(f"/channel/{channel_id}")
    cursor.execute(
    "SELECT * FROM videos WHERE id=?",
    (id,)
)

    video = cursor.fetchone()
    conn.close()
    return render_template(
    "edit_video.html",
    video=video
)
@app.route("/edit_comment/<int:id>", methods=["GET", "POST"])
def edit_comment(id):
    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()

    if request.method == "POST":

        comment = request.form["comment"]
        cursor.execute(
    "SELECT video_id FROM comments WHERE id=?",
    (id,)
)

        row = cursor.fetchone()

        video_id = row[0]
        cursor.execute(
            "UPDATE comments SET comment=? WHERE id=?",
            (comment,id)
        )

        conn.commit()

        conn.close()

        return redirect(f"/video/{video_id}")
    cursor.execute(
    "SELECT * FROM comments WHERE id=?",
    (id,)
)

    comment = cursor.fetchone()
    conn.close()
    return render_template(
    "edit_comment.html",
    comment=comment
)
@app.route("/delete_channel/<int:id>")
def delete_channel(id):
    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()
    cursor.execute(
    "SELECT id FROM videos WHERE channel_id=?",
    (id,)
)

    videos = cursor.fetchall()
    for video in videos:

        cursor.execute(
        "DELETE FROM comments WHERE video_id=?",
        (video[0],)
    )
    cursor.execute(
    "DELETE FROM videos WHERE channel_id=?",
    (id,)
)
    cursor.execute(
    "DELETE FROM channels WHERE id=?",
    (id,)
)
    conn.commit()
    conn.close()

    return redirect("/")
@app.route("/like/<int:id>")
def like(id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
    """
    UPDATE videos
    SET likes = likes + 1
    WHERE id=?
    """,
    (id,)
)

    conn.commit()
    conn.close()

    return redirect(f"/video/{id}")
@app.route("/dislike/<int:id>")
def dislike(id):

    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE videos
        SET dislikes = dislikes + 1
        WHERE id=?
        """,
        (id,)
    )

    conn.commit()

    conn.close()

    return redirect(f"/video/{id}")
if __name__ == "__main__":
    app.run(debug=True)