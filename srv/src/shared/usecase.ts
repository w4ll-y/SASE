export interface UseCase<I, R> {
    execute(input: I): Promise<R>;
}