FROM postgres:17-bookworm
COPY load.sh date_night_complete_schema_and_seed.sql /db/
USER postgres
CMD ["sh", "/db/load.sh"]
