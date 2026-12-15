from flask import current_app, render_template, request
from werkzeug.exceptions import HTTPException


def register_error_handlers(app):

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        status_code = error.code or 500

        messages = {
            400: "入力内容を確認してください。",
            404: "指定されたページまたは記事が見つかりません。",
            405: "許可されていない操作です。",
            500: "処理中にエラーが発生しました。"
        }

        message = messages.get(
            status_code,
            "リクエストの処理に失敗しました。"
        )

        response = error.get_response()

        if request.path.startswith("/api/"):
            response.set_data(current_app.json.dumps({
                "success": False,
                "message": message
            }))
            response.content_type = "application/json"
        else:
            response.set_data(render_template(
                "error.html",
                status_code=status_code,
                message=message
            ))
            response.content_type = "text/html; charset=utf-8"

        return response

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        current_app.logger.exception(
            "想定外のエラーが発生しました"
        )

        message = (
            "処理中にエラーが発生しました。"
            "時間をおいて再度お試しください。"
        )

        if request.path.startswith("/api/"):
            return {
                "success": False,
                "message": message
            }, 500

        return render_template(
            "error.html",
            status_code=500,
            message=message
        ), 500