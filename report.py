
from datetime import datetime

from extensions import db


class Report(db.Model):
    __tablename__ = "reports"

    id = db.Column(db.Integer, primary_key=True)

    report_no = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    patient_id = db.Column(
        db.Integer,
        nullable=False,
        index=True
    )

    patient_name = db.Column(
        db.String(150),
        nullable=False
    )

    test_name = db.Column(
        db.String(150),
        nullable=False
    )

    findings = db.Column(
        db.Text,
        nullable=False
    )

    conclusion = db.Column(
        db.Text,
        nullable=False
    )

    notes = db.Column(db.Text, nullable=True)

    reporting_doctor = db.Column(
        db.String(150),
        nullable=True
    )

    qualification = db.Column(
        db.String(200),
        nullable=True
    )

    status = db.Column(
        db.String(20),
        default="pending",
        nullable=False
    )

    approved_by = db.Column(
        db.String(150),
        nullable=True
    )

    approved_at = db.Column(
        db.DateTime,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    def __repr__(self):
        return f"<Report {self.report_no}>"
