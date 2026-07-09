import os
import json
from openai import OpenAI
from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip, vfx

class VideoEditor:
    def __init__(self):
        # We rely on OPENAI_API_KEY being set in the environment
        self.client = OpenAI()
        self.output_dir = "assets/clips"
        os.makedirs(self.output_dir, exist_ok=True)

    def extract_audio(self, video_path):
        """Extract audio from the video file for transcription."""
        print("Extracting audio for transcription...")
        clip = VideoFileClip(video_path)
        audio_path = os.path.splitext(video_path)[0] + ".mp3"
        clip.audio.write_audiofile(audio_path, logger=None)
        clip.close()
        return audio_path

    def transcribe_audio(self, audio_path):
        """Transcribe audio using OpenAI Whisper."""
        print("Transcribing audio with Whisper...")
        with open(audio_path, "rb") as audio_file:
            transcript = self.client.audio.transcriptions.create(
                model="whisper-1", 
                file=audio_file,
                response_format="verbose_json"
            )
        return transcript

    def find_viral_moments(self, transcript_text):
        """Ask the LLM to find the best 15-60s moments."""
        print("Analyzing transcript for viral moments...")
        prompt = f"""
        You are an expert social media manager.
        Read the following video transcript and identify the single most engaging, "viral" moment that would make a great TikTok or YouTube Short.
        The moment should be between 15 and 60 seconds long.
        Return the start and end times in seconds, and a short title for the clip.
        Output ONLY a JSON object with this format:
        {{"start_time": 10.5, "end_time": 45.2, "title": "The Craziest Part"}}

        Transcript:
        {transcript_text}
        """
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )
        try:
            result = json.loads(response.choices[0].message.content)
            return [result] # Returning a list to support multiple moments later
        except Exception as e:
            print(f"Error parsing LLM response: {e}")
            return []

    def edit_clip(self, video_path, moment):
        """Crop to 9:16 and save the subclip."""
        print(f"Editing clip: {moment['title']} ({moment['start_time']}s - {moment['end_time']}s)...")
        clip = VideoFileClip(video_path).subclip(moment['start_time'], moment['end_time'])
        
        # Crop to 9:16 center
        w, h = clip.size
        target_aspect = 9 / 16.0
        current_aspect = w / float(h)
        
        if current_aspect > target_aspect:
            # Video is wider than 9:16, crop width
            new_w = int(h * target_aspect)
            x_center = w / 2
            x1 = x_center - new_w / 2
            x2 = x_center + new_w / 2
            cropped_clip = clip.crop(x1=x1, y1=0, x2=x2, y2=h)
        else:
            # Video is taller, crop height (rare for 16:9 source)
            new_h = int(w / target_aspect)
            y_center = h / 2
            y1 = y_center - new_h / 2
            y2 = y_center + new_h / 2
            cropped_clip = clip.crop(x1=0, y1=y1, x2=w, y2=y2)

        # TODO: Add dynamic captions (burn-in) using TextClip and CompositeVideoClip.
        # This requires more complex logic to map transcript words to timestamps.
        
        output_filename = os.path.join(self.output_dir, f"{moment['title'].replace(' ', '_')}.mp4")
        cropped_clip.write_videofile(
            output_filename, 
            codec="libx264", 
            audio_codec="aac", 
            logger=None,
            threads=4
        )
        
        cropped_clip.close()
        clip.close()
        
        return output_filename

    def process_video(self, video_path):
        """End-to-end processing of a downloaded video."""
        audio_path = self.extract_audio(video_path)
        transcript = self.transcribe_audio(audio_path)
        
        moments = self.find_viral_moments(transcript.text)
        
        output_files = []
        for moment in moments:
            out_file = self.edit_clip(video_path, moment)
            output_files.append(out_file)
            
        return output_files
